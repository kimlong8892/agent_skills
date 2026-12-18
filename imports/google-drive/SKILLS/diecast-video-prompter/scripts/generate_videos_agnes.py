#!/usr/bin/env python3
"""
Auto-generate 4 vertical 9:16 video clips for a diecast product folder
using Agnes Video 2.5 Flash (agnes-video-2.5-flash — $0/s Angel User Trial).

Reads:
  - <folder>/index.html  (#pos-1 .. #pos-4)
  - <folder>/1.png .. 4.png (fallback: .webp, .jpg)

Outputs:
  - <folder>/videos/1_agnes.mp4 .. 4_agnes.mp4 (720x1280, 9:16, 12s default)

Optional:
  - --auto-edit: if a voice .mp3 exists in <folder>/ or <folder>/videos/,
    moves it into <folder>/videos/ and runs diecast-video-editor automatically.
"""

import argparse
import concurrent.futures
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple


SKILL_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = SKILL_DIR / ".env"


def load_env_file(path: Path) -> Dict[str, str]:
    env: Dict[str, str] = {}
    if not path.is_file():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def get_config(key: str, file_env: Dict[str, str], default: str = "") -> str:
    return os.environ.get(key) or file_env.get(key) or default


def parse_prompts_from_html(index_html: Path) -> Dict[int, str]:
    text = index_html.read_text(encoding="utf-8")
    prompts: Dict[int, str] = {}
    for step in range(1, 5):
        pattern = rf'id=["\']pos-{step}["\'][^>]*>([\s\S]*?)</div>'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = re.sub(r"<[^>]+>", "", match.group(1))
            prompts[step] = html.unescape(raw).strip()
    return prompts


def find_reference_image(folder: Path, step: int) -> Optional[Path]:
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = folder / f"{step}.{ext}"
        if p.is_file():
            return p
    return None


def existing_step_video(videos_dir: Path, step: int) -> Optional[Path]:
    for pattern in (
        f"{step}_*.mp4",
        f"{step}.mp4",
        f"scene_{step}_*.mp4",
        f"toyclip_scene_{step}_*.mp4",
    ):
        for m in sorted(videos_dir.glob(pattern)):
            if m.stat().st_size > 100_000:
                return m
    return None


def ensure_min_image_size(filepath: Path, min_side: int = 280) -> Path:
    """Ensure both width and height >= 256px (Agnes requirement: 256..5760px)."""
    try:
        from PIL import Image

        with Image.open(filepath) as im:
            w, h = im.size
            if min(w, h) >= 256:
                return filepath
            scale = min_side / float(min(w, h))
            nw, nh = round(w * scale), round(h * scale)
            resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
            resized.save(filepath)
            print(f"📐 Đã tự nâng kích thước {filepath.name} từ {w}x{h} → {nw}x{nh} (>=256px)", flush=True)
    except Exception:
        pass
    return filepath


def parse_cooldown_wait_seconds(err_text: str) -> Optional[int]:
    """Parse 'Try again after HH:MM:SS' (UTC) from Agnes daily quota message."""
    m = re.search(r"Try again after\s+(\d{2}):(\d{2}):(\d{2})", err_text)
    if not m:
        return None
    hh, mm, ss = int(m.group(1)), int(m.group(2)), int(m.group(3))
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    target_utc = now_utc.replace(hour=hh, minute=mm, second=ss, microsecond=0)
    if target_utc <= now_utc - datetime.timedelta(seconds=5):
        target_utc += datetime.timedelta(days=1)
    wait_s = max(10, int((target_utc - now_utc).total_seconds()) + 6)
    return min(wait_s, 3600)


def upload_local_image(filepath: Path) -> str:
    """Upload a local image to a fast direct-URL host readable by Agnes AI."""
    filepath = ensure_min_image_size(filepath)
    # 1) freeimage.host (fast global Cloudflare CDN https://iili.io/...)
    try:
        res = subprocess.run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "30",
                "-F",
                f"source=@{filepath}",
                "https://freeimage.host/api/1/upload?key=6d207e02198a847aa98d0a2a901485a5&format=json",
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            url = data.get("image", {}).get("url", "")
            if url.startswith("http"):
                return url
    except Exception:
        pass

    # 2) Fallback: catbox.moe (direct files.catbox.moe)
    try:
        res = subprocess.run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "30",
                "-F",
                "reqtype=fileupload",
                "-F",
                f"fileToUpload=@{filepath}",
                "https://catbox.moe/user/api.php",
            ],
            capture_output=True,
            text=True,
        )
        url = res.stdout.strip()
        if res.returncode == 0 and url.startswith("http"):
            return url
    except Exception:
        pass

    # 3) Fallback: litterbox.catbox.moe (1h expiry)
    try:
        res = subprocess.run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "30",
                "-F",
                "reqtype=fileupload",
                "-F",
                "time=1h",
                "-F",
                f"fileToUpload=@{filepath}",
                "https://litterbox.catbox.moe/resources/internals/api.php",
            ],
            capture_output=True,
            text=True,
        )
        url = res.stdout.strip()
        if res.returncode == 0 and url.startswith("http"):
            return url
    except Exception:
        pass

    raise RuntimeError(f"Không thể upload ảnh {filepath.name} lấy public URL.")


def generate_single_step(
    step: int,
    img_path: Path,
    raw_prompt: str,
    out_file: Path,
    api_key: str,
    base_url: str,
    poll_base: str,
    model: str,
    mode: str,
    seconds: int,
    aspect_ratio: str,
    poll_interval: int,
    max_wait: int,
    retries: int,
    stagger_delay: float,
    dry_run: bool,
) -> Tuple[int, bool, str]:
    if stagger_delay > 0 and not dry_run:
        time.sleep(stagger_delay)

    prompt = raw_prompt
    if mode == "reference" and "<Picture 1>" not in prompt:
        prompt = f"Use the exact model vehicle in <Picture 1> as reference, preserving its exact color, proportions, and details. {prompt}"

    if dry_run:
        return (
            step,
            True,
            f"[DRY-RUN] {img_path.name} -> {out_file.name} | mode={mode} | {seconds}s | 720P | {aspect_ratio} | prompt={len(prompt)} chars",
        )

    last_err = ""
    for attempt in range(1, retries + 2):
        try:
            print(f"☁️  [Bước {step}] Upload {img_path.name} (lần {attempt})...", flush=True)
            img_url = upload_local_image(img_path)
            print(f"✅ [Bước {step}] URL ảnh: {img_url}", flush=True)

            body: Dict[str, object] = {
                "model": model,
                "prompt": prompt,
                "seconds": str(seconds),
                "mode": mode,
                "size": "720P",
            }
            if mode == "reference":
                body["aspect_ratio"] = aspect_ratio
                body["images"] = [img_url]
            elif mode == "keyframe":
                body["first_frame"] = img_url
            else:
                body["aspect_ratio"] = aspect_ratio

            create_res = subprocess.run(
                [
                    "curl",
                    "-sS",
                    "--max-time",
                    "60",
                    "-X",
                    "POST",
                    f"{base_url.rstrip('/')}/videos",
                    "-H",
                    f"Authorization: Bearer {api_key}",
                    "-H",
                    "Content-Type: application/json",
                    "-d",
                    json.dumps(body, ensure_ascii=False),
                ],
                capture_output=True,
                text=True,
            )
            if create_res.returncode != 0:
                raise RuntimeError(f"curl POST error: {create_res.stderr.strip()}")

            cdata = json.loads(create_res.stdout)
            video_id = cdata.get("video_id") or cdata.get("id") or ""
            if not video_id:
                err_txt = create_res.stdout.strip()[:350]
                if "rate_limit" in err_txt.lower():
                    raise RuntimeError(f"RATE_LIMIT: {err_txt}")
                raise RuntimeError(f"Tạo task thất bại: {err_txt}")

            print(f"🎬 [Bước {step}] Đã tạo task: {video_id} ({seconds}s, 720P, {aspect_ratio})", flush=True)

            elapsed = 0
            video_url = ""
            last_log_status = ""
            while elapsed < max_wait:
                poll_res = subprocess.run(
                    [
                        "curl",
                        "-sS",
                        "--max-time",
                        "30",
                        f"{poll_base.rstrip('/')}/agnesapi?video_id={video_id}&model_name={model}",
                        "-H",
                        f"Authorization: Bearer {api_key}",
                    ],
                    capture_output=True,
                    text=True,
                )
                status = "unknown"
                progress = 0
                url = ""
                err_msg = ""
                if poll_res.returncode == 0 and poll_res.stdout.strip():
                    try:
                        pdata = json.loads(poll_res.stdout)
                        status = str(pdata.get("status", "unknown"))
                        progress = pdata.get("progress", 0)
                        url = str(pdata.get("url") or "")
                        err_obj = pdata.get("error") or pdata.get("detail") or ""
                        if isinstance(err_obj, dict):
                            err_msg = str(err_obj.get("message") or json.dumps(err_obj))
                        else:
                            err_msg = str(err_obj)
                    except Exception:
                        pass

                tag = f"{status}:{progress}"
                if tag != last_log_status or elapsed % 30 == 0:
                    print(f"   [Bước {step} | {elapsed}s] status={status} progress={progress}%", flush=True)
                    last_log_status = tag

                if status == "completed" and url:
                    video_url = url
                    break
                if status == "failed":
                    raise RuntimeError(f"Agnes failed: {err_msg or poll_res.stdout.strip()[:250]}")

                time.sleep(poll_interval)
                elapsed += poll_interval

            if not video_url:
                raise RuntimeError(f"Quá thời gian chờ {max_wait}s (video_id={video_id})")

            out_file.parent.mkdir(parents=True, exist_ok=True)
            dl_res = subprocess.run(
                ["curl", "-fLsS", "--max-time", "120", video_url, "-o", str(out_file)],
                capture_output=True,
                text=True,
            )
            if dl_res.returncode != 0 or not out_file.is_file() or out_file.stat().st_size < 50_000:
                raise RuntimeError(f"Tải video thất bại: {dl_res.stderr.strip()}")

            size_mb = out_file.stat().st_size / (1024 * 1024)
            return (step, True, f"{out_file.name} ({size_mb:.2f} MB, {seconds}s)")

        except Exception as exc:
            last_err = str(exc)
            print(f"⚠️  [Bước {step}] Lỗi lần {attempt}: {last_err}", file=sys.stderr, flush=True)
            if attempt <= retries:
                cooldown_s = parse_cooldown_wait_seconds(last_err)
                if cooldown_s is not None:
                    resume_local = (datetime.datetime.now() + datetime.timedelta(seconds=cooldown_s)).strftime("%H:%M:%S")
                    print(
                        f"⏳ [Bước {step}] Chạm giới hạn 1 clip/30 phút gói Free — tự động chờ {cooldown_s}s (tới ~{resume_local} giờ máy) rồi tạo tiếp...",
                        flush=True,
                    )
                    time.sleep(cooldown_s)
                else:
                    wait_s = 25 * attempt if "RATE_LIMIT" in last_err else 6
                    print(f"⏳ [Bước {step}] Đợi {wait_s}s rồi thử lại...", flush=True)
                    time.sleep(wait_s)

    return (step, False, last_err)


def run_auto_edit(folder: Path, workspace_root: Path) -> int:
    videos_dir = folder / "videos"
    for mp3 in sorted(folder.glob("*.mp3")):
        target = videos_dir / mp3.name
        if not target.exists():
            shutil.move(str(mp3), str(target))
            print(f"🎙️  Đã chuyển file voice vào videos/: {mp3.name}", flush=True)

    mp3s = list(videos_dir.glob("*.mp3"))
    if not mp3s:
        print("\nℹ️  Đã có đủ 4 clip AI trong videos/! Chưa thấy file voice .mp3.", flush=True)
        print(f"👉 Bạn chỉ cần tạo file audio ElevenLabs (.mp3) bỏ vào {folder} rồi gọi /diecast-video-editor.", flush=True)
        return 0

    editor_script = workspace_root / ".agents/skills/diecast-video-editor/scripts/edit_video.py"
    if not editor_script.is_file():
        print(f"⚠️  Không tìm thấy script editor tại {editor_script}", file=sys.stderr)
        return 1

    print("\n🎬 Đã đủ 4 clip + file voice .mp3 → Tự động chạy /diecast-video-editor...", flush=True)
    res = subprocess.run([sys.executable, str(editor_script), "--input", str(videos_dir)])
    return res.returncode


def main() -> int:
    file_env = load_env_file(ENV_FILE)

    parser = argparse.ArgumentParser(
        description="Tự động tạo 4 video 9:16 từ index.html + ảnh 1..4 bằng Agnes Video 2.5 Flash"
    )
    parser.add_argument("folder", help="Thư mục sản phẩm (VD: 67 hoặc /path/to/67)")
    parser.add_argument(
        "--seconds",
        type=int,
        default=int(get_config("AGNES_SECONDS", file_env, "12")),
        choices=range(4, 13),
        metavar="4..12",
        help="Thời lượng mỗi clip (4–12 giây, mặc định: 12s)",
    )
    parser.add_argument(
        "--mode",
        default=get_config("AGNES_MODE", file_env, "reference"),
        choices=["reference", "keyframe"],
        help="Chế độ tạo video: reference (hỗ trợ 9:16 + <Picture 1>, mặc định) hoặc keyframe",
    )
    parser.add_argument(
        "--aspect",
        default=get_config("AGNES_ASPECT_RATIO", file_env, "9:16"),
        choices=["9:16", "16:9", "1:1", "3:4", "4:3", "21:9"],
        help="Tỉ lệ khung hình (mặc định: 9:16 → 720x1280)",
    )
    parser.add_argument("--steps", default="1,2,3,4", help="Danh sách bước cần tạo (VD: 1,2,3,4 hoặc chỉ 2,4)")
    parser.add_argument("--concurrency", type=int, default=1, help="Số clip chạy song song (mặc định: 1 cho gói Free tránh rate_limit)")
    parser.add_argument("--poll-interval", type=int, default=4, help="Chu kỳ poll trạng thái (giây, mặc định: 4)")
    parser.add_argument("--max-wait", type=int, default=600, help="Thời gian chờ tối đa mỗi clip (giây, mặc định: 600)")
    parser.add_argument("--retries", type=int, default=3, help="Số lần tự thử lại nếu lỗi mạng/rate limit (mặc định: 3)")
    parser.add_argument("--force", action="store_true", help="Tạo lại cả những bước đã có file MP4 trong videos/")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra ảnh & prompt, không gọi API")
    parser.add_argument(
        "--auto-edit",
        action="store_true",
        help="Nếu đã có file voice .mp3 trong thư mục, tự động chạy /diecast-video-editor sau khi tạo xong 4 clip",
    )
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        print(f"❌ Không tìm thấy thư mục: {folder}", file=sys.stderr)
        return 1

    index_html = folder / "index.html"
    if not index_html.is_file():
        print(f"❌ Không tìm thấy {index_html}. Hãy chạy /diecast-video-prompter trước!", file=sys.stderr)
        return 1

    api_key = get_config("AGNES_API_KEY", file_env)
    base_url = get_config("AGNES_BASE_URL", file_env, "https://apihub.agnes-ai.com/v1")
    poll_base = get_config("AGNES_POLL_BASE", file_env, "https://apihub.agnes-ai.com")
    model = get_config("AGNES_MODEL", file_env, "agnes-video-2.5-flash")

    if not api_key and not args.dry_run:
        print(f"❌ Chưa cấu hình AGNES_API_KEY (trong biến môi trường hoặc {ENV_FILE}).", file=sys.stderr)
        return 1

    prompts = parse_prompts_from_html(index_html)
    steps = [int(t.strip()) for t in args.steps.split(",") if t.strip().isdigit() and 1 <= int(t.strip()) <= 4]
    if not steps:
        print("❌ Tham số --steps không hợp lệ (VD: 1,2,3,4)", file=sys.stderr)
        return 1

    videos_dir = folder / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)

    print("🚀 Diecast Auto Video Generator — Agnes Video 2.5 Flash")
    print(f"📂 Thư mục:  {folder}")
    print(f"🤖 Model:    {model} | mode={args.mode} | {args.seconds}s | 720P | {args.aspect}")
    print(f"🎯 Các bước: {steps} (song song tối đa {args.concurrency} luồng)\n", flush=True)

    jobs: List[Tuple[int, Path, str, Path]] = []
    for step in steps:
        existing = existing_step_video(videos_dir, step)
        if existing and not args.force:
            print(f"⏭️  Bước {step}: Đã có sẵn {existing.name} (bỏ qua; dùng --force để tạo lại).", flush=True)
            continue
        img = find_reference_image(folder, step)
        prompt = prompts.get(step)
        if not img:
            print(f"❌ Bước {step}: Thiếu ảnh {step}.png / {step}.webp trong {folder}", file=sys.stderr)
            return 1
        if not prompt:
            print(f"❌ Bước {step}: Thiếu prompt #pos-{step} trong {index_html}", file=sys.stderr)
            return 1
        jobs.append((step, img, prompt, videos_dir / f"{step}_agnes.mp4"))

    failed: List[int] = []
    if jobs:
        max_workers = max(1, min(args.concurrency, len(jobs)))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = []
            for idx, (step, img, prompt, out_file) in enumerate(jobs):
                fut = pool.submit(
                    generate_single_step,
                    step=step,
                    img_path=img,
                    raw_prompt=prompt,
                    out_file=out_file,
                    api_key=api_key,
                    base_url=base_url,
                    poll_base=poll_base,
                    model=model,
                    mode=args.mode,
                    seconds=args.seconds,
                    aspect_ratio=args.aspect,
                    poll_interval=args.poll_interval,
                    max_wait=args.max_wait,
                    retries=args.retries,
                    stagger_delay=idx * 2.5,
                    dry_run=args.dry_run,
                )
                futures.append(fut)

            for fut in concurrent.futures.as_completed(futures):
                step, ok, info = fut.result()
                if ok:
                    print(f"✨ [Bước {step}] OK → {info}", flush=True)
                else:
                    print(f"❌ [Bước {step}] THẤT BẠI → {info}", file=sys.stderr, flush=True)
                    failed.append(step)

    if failed:
        failed.sort()
        print(f"\n⚠️  Có {len(failed)} bước thất bại: {failed}", file=sys.stderr)
        print(
            f"👉 Chạy lại riêng các bước lỗi: python3 {Path(__file__)} {folder} --steps {','.join(map(str, failed))}",
            file=sys.stderr,
        )
        return 1

    print(f"\n✅ HOÀN TẤT SINH VIDEO CHO THƯ MỤC {folder.name}!", flush=True)
    if args.auto_edit and not args.dry_run:
        workspace_root = Path(__file__).resolve().parents[4]
        return run_auto_edit(folder, workspace_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
