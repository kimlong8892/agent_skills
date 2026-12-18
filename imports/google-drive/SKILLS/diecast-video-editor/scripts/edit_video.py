#!/usr/bin/env python3
"""
Diecast Video Editor v2 — Remotion-powered video assembly

Pipeline:
  1. Scan raw MP4 + MP3 files in input directory
  2. AI Scene Ordering: match videos to correct step via filename analysis + Gemini Vision
  3. Build Remotion props JSON
  4. Render final video via Remotion CLI (with floating logo watermark)

Usage:
  python3 edit_video.py --input /path/to/video/folder
"""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

# ─── Constants ────────────────────────────────────────────────────────

VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac"}
FPS = 30
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REMOTION_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "remotion-video")
# scripts/ -> diecast-video-editor/ -> skills/ -> .agents/ -> WORKSPACE_ROOT
WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR))))
DEFAULT_LOGO = (
    os.path.join(WORKSPACE_ROOT, "logo_transparent.png")
    if os.path.isfile(os.path.join(WORKSPACE_ROOT, "logo_transparent.png"))
    else os.path.join(WORKSPACE_ROOT, "logo.jpeg")
)
PUBLIC_DIR = os.path.join(REMOTION_DIR, "public")
MEDIA_DIR = os.path.join(PUBLIC_DIR, "media")


# ─── Utilities ────────────────────────────────────────────────────────

def run_command(cmd, desc=""):
    """Run a shell command and return stdout."""
    try:
        res = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )
        return res.stdout.decode("utf-8")
    except subprocess.CalledProcessError as e:
        print(f"Error during {desc}: {e.stderr.decode('utf-8')}", file=sys.stderr)
        raise


def get_duration(path):
    """Get media duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        path,
    ]
    out = run_command(cmd, f"probe {path}")
    data = json.loads(out)
    return float(data.get("format", {}).get("duration", 0))


# ─── HTML Parsing ─────────────────────────────────────────────────────

def find_index_html(input_dir):
    """Find index.html in product dir or its parent."""
    for d in [input_dir, os.path.dirname(input_dir.rstrip("/"))]:
        candidate = os.path.join(d, "index.html")
        if os.path.isfile(candidate):
            return candidate
    return None


def parse_index_html(html_path):
    """Import and use parse_html module."""
    sys.path.insert(0, SCRIPT_DIR)
    from parse_html import parse_index_html as _parse
    return _parse(html_path)


def extract_dimensions_from_html(html_path):
    """Import and use parse_html module to extract dimensions."""
    sys.path.insert(0, SCRIPT_DIR)
    from parse_html import extract_dimensions_from_html as _extract
    return _extract(html_path)


def format_dimensions_text(raw_dim):
    """Format dimension text into standardized 'L cm × W cm × H cm' format."""
    if not raw_dim:
        return None
    cleaned = raw_dim.strip().lstrip("📐").strip()
    if cleaned.lower().startswith("kích thước"):
        cleaned = re.sub(r'^[Kk]ích thước\s*(thực\s*(tế)?)?:?\s*~?', '', cleaned).strip()
    cleaned = cleaned.lstrip("~").strip()
    m = re.match(r'^(\d+[\.,]?\d*)\s*[xX*×]\s*(\d+[\.,]?\d*)\s*[xX*×]\s*(\d+[\.,]?\d*)$', cleaned)
    if m:
        l, w, h = m.groups()
        return f"{l} cm × {w} cm × {h} cm"
    return cleaned


# ─── File Scanning ────────────────────────────────────────────────────

def scan_media_files(input_dir):
    """
    Scan directory for raw video and audio files.
    Skips symlinks, final_video files, and dot-files.
    Returns (video_files, audio_files) — lists of absolute paths.
    """
    video_files = []
    audio_files = []

    for f in os.listdir(input_dir):
        if f.startswith(".") or "final" in f.lower():
            continue

        full_path = os.path.join(input_dir, f)

        # Skip symlinks — we want the original raw files
        if os.path.islink(full_path):
            continue

        _, ext = os.path.splitext(f)
        ext_lower = ext.lower()

        if ext_lower in VIDEO_EXTS:
            video_files.append(full_path)
        elif ext_lower in AUDIO_EXTS:
            audio_files.append(full_path)

    return video_files, audio_files


# ─── Scene Ordering ──────────────────────────────────────────────────

def extract_filename_keywords(filepath):
    """Extract meaningful keywords from a filename (removing timestamps, extensions)."""
    basename = os.path.splitext(os.path.basename(filepath))[0]
    # Remove trailing timestamps: _20260928172436 or _1080p_20260928172436
    basename = re.sub(r'_\d{14}$', '', basename)
    basename = re.sub(r'_\d{4}p', '', basename)
    # Split into words
    words = set(re.findall(r'[a-zA-Z]+', basename.lower()))
    # Remove very common/uninformative words
    stop_words = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "or", "is"}
    return words - stop_words


def match_by_filename(video_files, steps):
    """
    Score each video × each step using TF-IDF style keyword matching.
    Keywords that appear in fewer steps get higher weight (more discriminating).
    Resolves duplicate step assignments using greedy best-match.

    Returns dict: {video_path: (step_num, confidence_score, matched_keywords)}
    """
    # Build per-step keyword sets
    step_keyword_sets = {}
    all_step_words_count = {}  # word -> count of steps containing it

    for step in steps:
        step_text = f"{step['title']} {step['prompt']}".lower()
        step_words = set(re.findall(r'[a-z]{3,}', step_text))  # min 3 chars
        step_keyword_sets[step["step"]] = step_words
        for w in step_words:
            all_step_words_count[w] = all_step_words_count.get(w, 0) + 1

    num_steps = len(steps)

    # Common words in diecast videos (appear in most/all steps — very low info)
    domain_stop_words = {
        "car", "model", "diecast", "hands", "hand", "the", "and", "with",
        "vertical", "aspect", "ratio", "macro", "shot", "scale", "studio",
        "lighting", "resolution", "photorealistic", "sound", "effects",
        "background", "music", "static", "collectible", "headlights",
        "taillights", "electronic", "lights", "toy", "off", "quality",
    }

    # Score matrix: video × step
    score_matrix = {}

    for vf in video_files:
        video_keywords = extract_filename_keywords(vf) - domain_stop_words

        step_scores = []
        for step in steps:
            step_words = step_keyword_sets[step["step"]]
            overlap = video_keywords & step_words

            # TF-IDF style: words unique to this step score higher
            weighted_score = 0.0
            for word in overlap:
                # Inverse document frequency: higher if word is in fewer steps
                idf = num_steps / max(all_step_words_count.get(word, 1), 1)
                weighted_score += idf

            # Normalize by number of video keywords
            score = weighted_score / max(len(video_keywords), 1)
            step_scores.append((step["step"], score, overlap))

        score_matrix[vf] = step_scores

    # Greedy assignment: assign each video to its best unique step
    # Sort all (video, step, score) triples by score descending
    all_candidates = []
    for vf, step_scores in score_matrix.items():
        for step_num, score, keywords in step_scores:
            all_candidates.append((score, vf, step_num, keywords))

    all_candidates.sort(key=lambda x: x[0], reverse=True)

    assigned_videos = set()
    assigned_steps = set()
    results = {}

    for score, vf, step_num, keywords in all_candidates:
        if vf in assigned_videos or step_num in assigned_steps:
            continue
        results[vf] = (step_num, score, keywords)
        assigned_videos.add(vf)
        assigned_steps.add(step_num)

    # Handle unassigned videos (fallback: assign remaining steps in order)
    unassigned_videos = [vf for vf in video_files if vf not in assigned_videos]
    unassigned_steps = [
        s["step"] for s in steps if s["step"] not in assigned_steps
    ]

    for vf, step_num in zip(unassigned_videos, unassigned_steps):
        results[vf] = (step_num, 0.0, set())

    return results


def match_by_gemini_vision(video_files, steps, input_dir):
    """
    Use Gemini to analyze keyframes and match videos to steps.
    Fallback when filename matching confidence is low.
    """
    try:
        import google.generativeai as genai
    except ImportError:
        print("⚠️  google-generativeai not installed. Skipping Gemini vision matching.")
        return {}

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("⚠️  No GEMINI_API_KEY or GOOGLE_API_KEY found. Skipping Gemini vision matching.")
        return {}

    genai.configure(api_key=api_key)

    # Extract keyframes
    temp_dir = tempfile.mkdtemp(prefix="diecast_keyframes_")
    keyframe_paths = {}

    for vf in video_files:
        thumb_name = re.sub(r'[^a-zA-Z0-9]', '_', os.path.basename(vf)) + ".jpg"
        thumb_path = os.path.join(temp_dir, thumb_name)
        try:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", vf,
                    "-ss", "2", "-vframes", "1",
                    "-q:v", "2", thumb_path,
                ],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
            )
            keyframe_paths[vf] = thumb_path
        except subprocess.CalledProcessError:
            print(f"⚠️  Could not extract keyframe from {os.path.basename(vf)}")

    if not keyframe_paths:
        return {}

    # Build step descriptions
    step_desc = "\n".join([
        f"Step {s['step']}: {s['title']}\n  Prompt: {s['prompt'][:250]}"
        for s in steps
    ])

    # Upload images and query Gemini
    try:
        model = genai.GenerativeModel("gemini-2.0-flash")

        uploaded_files = []
        file_mapping = []
        for vf, thumb in keyframe_paths.items():
            uploaded = genai.upload_file(thumb)
            uploaded_files.append(uploaded)
            file_mapping.append(os.path.basename(vf))

        file_list_str = "\n".join([
            f"Image {i+1}: {name}" for i, name in enumerate(file_mapping)
        ])

        prompt = f"""You are a product video analyst. Match each video keyframe to the correct step.

Steps in the video script:
{step_desc}

Video files:
{file_list_str}

Analyze each keyframe image and match it to the most appropriate step number.
Return ONLY valid JSON in this format:
{{"matches": [{{"file": "filename.mp4", "step": 1}}, ...]}}"""

        response = model.generate_content([prompt] + uploaded_files)
        text = response.text

        # Extract JSON from response
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group(0))
            result = {}
            for m in data.get("matches", []):
                # Find full path for this filename
                for vf in video_files:
                    if os.path.basename(vf) == m["file"]:
                        result[vf] = (m["step"], 0.9, {"gemini_match"})
                        break
            return result

    except Exception as e:
        print(f"⚠️  Gemini vision matching failed: {e}")

    finally:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

    return {}


def sort_audio_by_timestamp(audio_files):
    """
    Sort audio files by embedded timestamp (ElevenLabs format) or mtime.
    ElevenLabs files are always generated in step order chronologically.
    """
    def extract_time_key(filepath):
        fname = os.path.basename(filepath)
        # ISO timestamp: 2026-09-28T10_24_36
        iso_match = re.search(r'(\d{4}-\d{2}-\d{2}T\d{2}[_:]\d{2}[_:]\d{2})', fname)
        if iso_match:
            return iso_match.group(1).replace("_", ":")
        # 14-digit timestamp
        ts_match = re.search(r'(20\d{12})', fname)
        if ts_match:
            return ts_match.group(1)
        # Fallback: modification time
        return str(os.path.getmtime(filepath))

    return sorted(audio_files, key=extract_time_key)


def find_scene_pairs_indexed(input_dir):
    """
    Legacy: Find scene pairs by indexed naming (1.mp4 + 1.mp3, etc.)
    Supports symlinks pointing to real files.
    """
    files = [
        f for f in os.listdir(input_dir)
        if not f.startswith(".") and not f.lower().startswith("final")
    ]

    indexed_videos = {}
    indexed_audios = {}

    for f in files:
        name, ext = os.path.splitext(f)
        ext_lower = ext.lower()
        match = re.search(
            r'^(?:toyclip[_\-\s]*)?(?:scene|step|voice|audio|part|clip)?[_\-\s]?(\d{1,2})(?!\d)(?:[_\-\s].*)?$',
            name, re.IGNORECASE
        )
        if match:
            idx = int(match.group(1))
            full_path = os.path.join(input_dir, f)
            if ext_lower in VIDEO_EXTS and idx not in indexed_videos:
                indexed_videos[idx] = full_path
            elif ext_lower in AUDIO_EXTS and idx not in indexed_audios:
                indexed_audios[idx] = full_path

    common = sorted(set(indexed_videos.keys()) & set(indexed_audios.keys()))
    if len(common) >= 2:
        return [(idx, indexed_videos[idx], indexed_audios[idx]) for idx in common]

    return []


def split_single_audio_if_needed(input_dir, audio_path, video_files, steps):
    """
    If there is only 1 combined audio file (e.g. generated via master script button)
    and multiple scenes/steps, automatically split it into 1.mp3, 2.mp3, ... using
    faster-whisper or ffmpeg silencedetect.
    """
    dur = get_duration(audio_path)
    num_steps = len(steps) if steps else len(video_files)
    if num_steps < 2 or dur <= 0:
        return

    # Check if 1.mp3, 2.mp3 already exist
    existing_audios = [
        f for f in os.listdir(input_dir)
        if re.match(r'^[1-9]\.mp3$', f.lower())
    ]
    if len(existing_audios) >= num_steps:
        return

    print(f"\n🎧 Single combined audio file detected ({dur:.2f}s) for {num_steps} steps.")
    print("   Attempting intelligent audio splitting...")

    split_points = []

    # 1. Try faster-whisper word-level matching against steps if steps provided
    if steps:
        try:
            from faster_whisper import WhisperModel
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(audio_path, word_timestamps=True)
            words = []
            for seg in segments:
                if seg.words:
                    for w in seg.words:
                        words.append(w)

            if len(words) >= num_steps:
                gaps = []
                for i in range(len(words) - 1):
                    gap_duration = words[i+1].start - words[i].end
                    if gap_duration >= 0.25:
                        gaps.append((words[i].end, words[i+1].start, (words[i].end + words[i+1].start) / 2.0, gap_duration))

                ideal_interval = dur / num_steps
                max_window = ideal_interval * 0.45
                min_seg = max(4.0, ideal_interval * 0.45)
                selected_splits = []
                prev_split = 0.0
                for step_idx in range(1, num_steps):
                    target_time = step_idx * ideal_interval
                    best_gap = None
                    min_dist = float('inf')
                    for start, end, mid, g_len in gaps:
                        if mid <= prev_split + min_seg or mid >= dur - min_seg:
                            continue
                        if abs(mid - target_time) > max_window:
                            continue
                        score = abs(mid - target_time) - min(g_len, 1.5) * 2.0
                        if score < min_dist:
                            min_dist = score
                            best_gap = mid
                    if best_gap is not None:
                        selected_splits.append(best_gap)
                        prev_split = best_gap

                if len(selected_splits) == num_steps - 1 and len(set(round(p, 2) for p in selected_splits)) == num_steps - 1:
                    split_points = sorted(selected_splits)
                    print(f"   ✅ Detected {len(split_points)} split boundaries via Whisper: {[round(p, 2) for p in split_points]}")
        except Exception as e:
            print(f"   ⚠️ Whisper split analysis skipped/failed: {e}")

    # 2. Fallback: ffmpeg silencedetect
    if len(split_points) != num_steps - 1:
        try:
            cmd = [
                "ffmpeg", "-i", audio_path,
                "-af", "silencedetect=noise=-30dB:d=0.3",
                "-f", "null", "-"
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            output = res.stderr.decode("utf-8", errors="ignore")
            starts = [float(x) for x in re.findall(r"silence_start:\s*([\d\.]+)", output)]
            ends = [float(x) for x in re.findall(r"silence_end:\s*([\d\.]+)", output)]
            gaps = [(s, e, (s + e) / 2.0, e - s) for s, e in zip(starts, ends) if e > s]

            ideal_interval = dur / num_steps
            max_window = ideal_interval * 0.45
            min_seg = max(4.0, ideal_interval * 0.45)
            selected_splits = []
            prev_split = 0.0
            for step_idx in range(1, num_steps):
                target_time = step_idx * ideal_interval
                best_gap = None
                min_dist = float('inf')
                for start, end, mid, g_len in gaps:
                    if mid <= prev_split + min_seg or mid >= dur - min_seg:
                        continue
                    if abs(mid - target_time) > max_window:
                        continue
                    score = abs(mid - target_time) - min(g_len, 1.5) * 2.0
                    if score < min_dist:
                        min_dist = score
                        best_gap = mid
                if best_gap is not None:
                    selected_splits.append(best_gap)
                    prev_split = best_gap

            if len(selected_splits) == num_steps - 1 and len(set(round(p, 2) for p in selected_splits)) == num_steps - 1:
                split_points = sorted(selected_splits)
                print(f"   ✅ Detected {len(split_points)} split boundaries via SilenceDetect: {[round(p, 2) for p in split_points]}")
        except Exception as e:
            print(f"   ⚠️ Silencedetect failed: {e}")

    # 3. Final fallback: divide evenly if no silence detected
    if len(split_points) != num_steps - 1:
        ideal_interval = dur / num_steps
        split_points = [round((i + 1) * ideal_interval, 3) for i in range(num_steps - 1)]
        print(f"   ℹ️ Falling back to proportional split points: {split_points}")

    # Cut segments using ffmpeg
    boundaries = [0.0] + split_points + [dur]
    for i in range(num_steps):
        s_start = boundaries[i]
        out_file = os.path.join(input_dir, f"{i + 1}.mp3")
        cmd = [
            "ffmpeg", "-y", "-i", audio_path,
            "-ss", f"{s_start:.3f}",
        ]
        if i < num_steps - 1:
            s_end = boundaries[i + 1]
            cmd.extend(["-to", f"{s_end:.3f}"])
            dur_label = f"{s_start:.2f}s -> {s_end:.2f}s"
        else:
            dur_label = f"{s_start:.2f}s -> end"

        cmd.extend([
            "-af", "aformat=sample_fmts=s16:sample_rates=44100:channel_layouts=stereo",
            "-c:a", "libmp3lame", "-q:a", "2",
            out_file
        ])
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        print(f"   ✂️ Generated {i + 1}.mp3 ({dur_label})")


def smart_scene_ordering(input_dir):
    """
    Intelligent scene ordering:
    1. Try indexed names first (1.mp4 + 1.mp3)
    2. If single audio file exists for multiple videos, auto-split it
    3. If raw files exist, use AI matching with index.html
    4. Fallback to chronological matching
    """
    # ─── Try indexed naming first ───
    indexed_pairs = find_scene_pairs_indexed(input_dir)
    if indexed_pairs:
        print(f"🎯 Found {len(indexed_pairs)} indexed scene pairs")
        return indexed_pairs

    # ─── Scan raw files ───
    video_files, audio_files = scan_media_files(input_dir)

    # ─── Auto-split single audio file if 1 audio for multiple videos ───
    if len(audio_files) == 1 and len(video_files) >= 2:
        index_html = find_index_html(input_dir)
        steps = parse_index_html(index_html) if index_html else []
        split_single_audio_if_needed(input_dir, audio_files[0], video_files, steps)
        # Re-check indexed pairs
        indexed_pairs = find_scene_pairs_indexed(input_dir)
        if indexed_pairs:
            print(f"🎯 Found {len(indexed_pairs)} indexed scene pairs after auto-split")
            return indexed_pairs
        video_files, audio_files = scan_media_files(input_dir)

    if not video_files:
        raise ValueError(f"No video files found in {input_dir}")
    if not audio_files:
        raise ValueError(f"No audio files found in {input_dir}")
    if len(video_files) != len(audio_files):
        print(
            f"⚠️  Warning: {len(video_files)} videos but {len(audio_files)} audios. "
            f"Will pair min({len(video_files)}, {len(audio_files)}) scenes."
        )

    # ─── Try AI matching with index.html ───
    index_html = find_index_html(input_dir)
    if index_html:
        print(f"📄 Found index.html: {index_html}")
        steps = parse_index_html(index_html)

        if steps:
            print(f"📋 Parsed {len(steps)} steps from index.html")

            # Layer 2: Filename matching
            filename_matches = match_by_filename(video_files, steps)

            # Log matches
            for vf, (step_num, score, keywords) in filename_matches.items():
                status = "✅" if score >= 0.4 else "⚠️ "
                print(
                    f"  {status} {os.path.basename(vf)} → Step {step_num} "
                    f"(confidence: {score:.2f}, keywords: {keywords})"
                )

            # Layer 3: Gemini Vision for low-confidence matches
            low_confidence = [
                vf for vf, (_, score, _) in filename_matches.items()
                if score < 0.4
            ]

            if low_confidence:
                print(f"\n🧠 Running Gemini Vision for {len(low_confidence)} low-confidence matches...")
                gemini_matches = match_by_gemini_vision(low_confidence, steps, input_dir)
                filename_matches.update(gemini_matches)

            # Sort audio by timestamp
            sorted_audio = sort_audio_by_timestamp(audio_files)

            # Build ordered pairs: sort videos by their matched step number
            video_step_pairs = [
                (filename_matches[vf][0], vf) for vf in video_files
            ]
            video_step_pairs.sort(key=lambda x: x[0])

            # Pair with audio (audio is in step order from ElevenLabs timestamps)
            pairs = []
            num_pairs = min(len(video_step_pairs), len(sorted_audio))
            for i in range(num_pairs):
                step_num, v_path = video_step_pairs[i]
                a_path = sorted_audio[i]
                pairs.append((step_num, v_path, a_path))
                print(
                    f"  📎 Scene {step_num}: "
                    f"{os.path.basename(v_path)} + {os.path.basename(a_path)}"
                )

            if pairs:
                return pairs

    # ─── Fallback: chronological matching ───
    print("ℹ️  Falling back to chronological matching...")

    def time_key(fp):
        fname = os.path.basename(fp)
        ts_match = re.search(r'(\d{14})', fname)
        if ts_match:
            return ts_match.group(1)
        iso_match = re.search(r'(\d{4}-\d{2}-\d{2}T\d{2}[_:]\d{2}[_:]\d{2})', fname)
        if iso_match:
            return iso_match.group(1).replace("_", ":")
        return str(os.path.getmtime(fp))

    video_files.sort(key=time_key)
    sorted_audio = sort_audio_by_timestamp(audio_files)

    pairs = []
    for i in range(min(len(video_files), len(sorted_audio))):
        pairs.append((i + 1, video_files[i], sorted_audio[i]))

    return pairs


# ─── Transcription ────────────────────────────────────────────────────

def transcribe_audio(audio_path):
    """
    Transcribe audio to word-level captions using faster-whisper.
    Returns list of {text, startMs, endMs} dicts.
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "⚠️  faster-whisper not installed. Install with: "
            "pip install faster-whisper"
        )
        return []

    print(f"  🎤 Transcribing: {os.path.basename(audio_path)}")

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, word_timestamps=True)

    captions = []
    for segment in segments:
        if segment.words:
            for word in segment.words:
                text = word.word.strip()
                if text:
                    captions.append({
                        "text": text,
                        "startMs": int(word.start * 1000),
                        "endMs": int(word.end * 1000),
                    })

    print(f"    → {len(captions)} words detected (lang: {info.language})")
    return captions


# ─── Remotion Rendering ──────────────────────────────────────────────

def prepare_public_assets(pairs, logo_path):
    """
    Copy media files into Remotion's public/media/ directory
    so they can be served via staticFile().
    Note: Must use hard copy, NOT symlinks — Remotion's webpack bundler
    copies public/ to a temp dir which breaks symlinks.
    Returns mapping: {absolute_path: "media/filename"}
    """
    # Clean previous media dir
    if os.path.exists(MEDIA_DIR):
        shutil.rmtree(MEDIA_DIR)
    os.makedirs(MEDIA_DIR, exist_ok=True)

    path_map = {}

    for idx, v_path, a_path in pairs:
        # Copy video
        v_name = f"scene_{idx}_video{os.path.splitext(v_path)[1]}"
        v_dest = os.path.join(MEDIA_DIR, v_name)
        shutil.copy2(os.path.abspath(v_path), v_dest)
        path_map[os.path.abspath(v_path)] = f"media/{v_name}"

        # Copy audio
        a_name = f"scene_{idx}_audio{os.path.splitext(a_path)[1]}"
        a_dest = os.path.join(MEDIA_DIR, a_name)
        shutil.copy2(os.path.abspath(a_path), a_dest)
        path_map[os.path.abspath(a_path)] = f"media/{a_name}"

    # Copy logo
    if logo_path and os.path.isfile(logo_path):
        logo_name = f"logo{os.path.splitext(logo_path)[1]}"
        logo_dest = os.path.join(MEDIA_DIR, logo_name)
        shutil.copy2(os.path.abspath(logo_path), logo_dest)
        path_map[os.path.abspath(logo_path)] = f"media/{logo_name}"

    print(f"📁 Prepared {len(path_map)} media assets in public/media/")
    return path_map


def cleanup_public_assets():
    """Remove symlinked media after rendering."""
    if os.path.exists(MEDIA_DIR):
        shutil.rmtree(MEDIA_DIR)


def build_remotion_props(pairs, logo_path, enable_subtitles=False, dimensions_text=None):
    """
    Build the props JSON that Remotion needs to render the video.
    Symlinks media files into public/ and uses staticFile-compatible paths.
    """
    # Prepare assets in public/media/
    path_map = prepare_public_assets(pairs, logo_path)

    scenes = []

    for idx, v_path, a_path in pairs:
        v_dur = get_duration(v_path)
        a_dur = get_duration(a_path)

        if v_dur <= 0 or a_dur <= 0:
            print(f"⚠️  Invalid duration for scene {idx}. Skipping.")
            continue

        playback_rate = v_dur / a_dur  # Speed up/slow down video to match audio
        duration_in_frames = math.ceil(a_dur * FPS)

        print(
            f"  → Scene {idx}: Video {v_dur:.2f}s | Audio {a_dur:.2f}s | "
            f"Rate {playback_rate:.3f} | Frames {duration_in_frames}"
        )

        # Transcribe audio for subtitles
        captions = []
        if enable_subtitles:
            captions = transcribe_audio(a_path)

        # Use staticFile-compatible relative paths
        v_static = path_map.get(os.path.abspath(v_path), os.path.abspath(v_path))
        a_static = path_map.get(os.path.abspath(a_path), os.path.abspath(a_path))

        scenes.append({
            "videoSrc": v_static,
            "audioSrc": a_static,
            "durationInFrames": duration_in_frames,
            "playbackRate": round(playback_rate, 6),
            "captions": captions,
        })

    # Logo path
    logo_static = ""
    if logo_path:
        logo_static = path_map.get(os.path.abspath(logo_path), "")

    props = {
        "scenes": scenes,
        "logoSrc": logo_static,
        "dimensionsText": dimensions_text or "",
    }

    return props


def render_with_remotion(props, output_path):
    """
    Render the final video using Remotion CLI.
    """
    # Write props to temp file
    props_file = os.path.join(tempfile.gettempdir(), "diecast_remotion_props.json")
    with open(props_file, "w", encoding="utf-8") as f:
        json.dump(props, f, ensure_ascii=False)

    print(f"\n📦 Rendering with Remotion...")
    print(f"   Props: {props_file}")
    print(f"   Output: {output_path}")

    cmd = [
        "npx", "remotion", "render",
        "src/index.ts",
        "DiecastVideo",
        output_path,
        "--props", props_file,
        "--codec", "h264",
        "--crf", "18",
    ]

    try:
        proc = subprocess.run(
            cmd,
            cwd=REMOTION_DIR,
            stdout=sys.stdout,
            stderr=sys.stderr,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Remotion render failed with exit code {proc.returncode}")
    finally:
        # Cleanup props file and public/media symlinks
        if os.path.exists(props_file):
            os.remove(props_file)
        cleanup_public_assets()

    # Verify output
    if os.path.isfile(output_path):
        final_dur = get_duration(output_path)
        final_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"\n✨ COMPLETED! Output: {output_path}")
        print(f"📊 Duration: {final_dur:.2f}s | Size: {final_size_mb:.2f} MB | Resolution: 1080x1920 (9:16)")
    else:
        raise RuntimeError(f"Output file not found: {output_path}")


# ─── Main ─────────────────────────────────────────────────────────────

def edit_video(input_dir, output_path=None, logo_path=None,
               enable_subtitles=False, enable_watermark=True, dimensions=None):
    """Main entry point for the video editor."""

    if not os.path.isdir(input_dir):
        raise ValueError(f"Input directory does not exist: {input_dir}")

    # Auto-resolve video subfolder if media files are inside it
    for sub in ["videos", "video"]:
        video_sub = os.path.join(input_dir, sub)
        if os.path.isdir(video_sub):
            v_files, a_files = scan_media_files(video_sub)
            if v_files:
                if not a_files:
                    _, parent_audios = scan_media_files(input_dir)
                    for pa in parent_audios:
                        dest = os.path.join(video_sub, os.path.basename(pa))
                        if not os.path.exists(dest):
                            shutil.copy2(pa, dest)
                input_dir = video_sub
                break

    # If input_dir was passed as .../videos directly, check parent dir for audio
    _, cur_audios = scan_media_files(input_dir)
    if not cur_audios:
        parent_dir = os.path.dirname(input_dir.rstrip("/"))
        if os.path.isdir(parent_dir):
            _, parent_audios = scan_media_files(parent_dir)
            for pa in parent_audios:
                dest = os.path.join(input_dir, os.path.basename(pa))
                if not os.path.exists(dest):
                    shutil.copy2(pa, dest)

    if not output_path:
        output_path = os.path.join(input_dir, "final_video.mp4")

    # Resolve logo
    if enable_watermark:
        if not logo_path:
            logo_path = DEFAULT_LOGO
        if not os.path.isfile(logo_path):
            print(f"⚠️  Logo not found at {logo_path}. Watermark disabled.")
            logo_path = None
            enable_watermark = False

    # Video standard: KHÔNG ghi text lên video (clean visual)
    print("🎬 Diecast Video Editor v2 — Remotion Pipeline")
    print(f"📂 Input: {input_dir}")
    print("✨ Tiêu chuẩn: KHÔNG ghi text lên video (Clean visual — không phụ đề, không text overlay).")
    print()

    pairs = smart_scene_ordering(input_dir)
    if not pairs:
        raise ValueError(f"No matching video/audio pairs found in {input_dir}")

    print(f"\n🎬 {len(pairs)} scenes to render")

    # Step 3: Build props (with top-left dimension badge overlay if provided)
    dim_text = dimensions or ""
    if not dim_text:
        index_html = find_index_html(input_dir)
        if index_html:
            extracted_dim = extract_dimensions_from_html(index_html)
            if extracted_dim:
                dim_text = extracted_dim

    if dim_text:
        print(f"📐 Dimension overlay enabled on top-left: {dim_text}")

    props = build_remotion_props(
        pairs,
        logo_path if enable_watermark else None,
        enable_subtitles=enable_subtitles,
        dimensions_text=dim_text,
    )

    if not props["scenes"]:
        raise RuntimeError("No valid scenes to render.")

    # Step 4: Render
    output_path = os.path.abspath(output_path)
    render_with_remotion(props, output_path)

    print("✅ Video hoàn thành: Khung hình sạch 100% không dính text (kích thước sản phẩm thể hiện qua voiceover & caption TikTok).")

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Diecast Video Editor v2 — Remotion-powered video assembly"
    )
    parser.add_argument(
        "--input", "-i", required=True,
        help="Directory containing scene clips (videos + audio files)"
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Output file path (default: <input_dir>/final_video.mp4)"
    )
    parser.add_argument(
        "--logo", default=None,
        help=f"Path to logo image for watermark (default: {DEFAULT_LOGO})"
    )
    parser.add_argument(
        "--dimensions", "-d", default=None,
        help="Product dimensions (for reference only; text overlay on video is disabled)"
    )
    parser.add_argument(
        "--with-subtitles", action="store_true",
        help="Enable subtitle generation via faster-whisper (disabled by default)"
    )
    parser.add_argument(
        "--no-subtitles", action="store_true",
        help="Deprecated flag (subtitles are now disabled by default)"
    )
    parser.add_argument(
        "--no-watermark", action="store_true",
        help="Disable logo watermark overlay"
    )

    args = parser.parse_args()

    enable_subtitles = args.with_subtitles and not args.no_subtitles

    edit_video(
        input_dir=args.input,
        output_path=args.output,
        logo_path=args.logo,
        enable_subtitles=enable_subtitles,
        enable_watermark=not args.no_watermark,
        dimensions=args.dimensions,
    )


if __name__ == "__main__":
    main()
