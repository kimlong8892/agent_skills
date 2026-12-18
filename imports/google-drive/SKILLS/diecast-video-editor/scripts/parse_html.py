#!/usr/bin/env python3
"""
parse_html.py — Parse index.html to extract step metadata for scene ordering.

Extracts:
  - Step number, title
  - Positive prompt (video description)
  - Voice script text
  - Reference image filename
"""

import re
import sys
from html.parser import HTMLParser


class StepParser(HTMLParser):
    """Parse step-card sections from the diecast video prompter HTML."""

    def __init__(self):
        super().__init__()
        self.steps = []
        self._current_step = None
        self._capture_tag = None
        self._capture_buffer = ""
        self._in_step_card = False
        self._depth = 0
        self._target_ids = {}  # id -> field mapping

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        cls = attr_dict.get("class", "")
        elem_id = attr_dict.get("id", "")

        # Detect step-card
        if "step-card" in cls:
            self._in_step_card = True
            self._current_step = {
                "step": len(self.steps) + 1,
                "title": "",
                "prompt": "",
                "voice_script": "",
                "ref_image": "",
            }

        if not self._in_step_card:
            return

        # Capture step-number text
        if "step-number" in cls:
            self._capture_tag = "step_number"
            self._capture_buffer = ""

        # Capture step-title text
        if "step-title" in cls:
            self._capture_tag = "step_title"
            self._capture_buffer = ""

        # Capture voice script (id like 'voice-1', 'vo-01', ...)
        if elem_id and re.match(r"(?:voice|vo)-\d+", elem_id):
            self._capture_tag = "voice_script"
            self._capture_buffer = ""

        # Capture positive prompt (id like 'prompt-1', 'pos-01', ...)
        if elem_id and re.match(r"(?:prompt|pos)-\d+", elem_id):
            self._capture_tag = "prompt"
            self._capture_buffer = ""

        # Capture reference image
        if tag == "img" and self._current_step:
            src = attr_dict.get("src", "")
            alt = attr_dict.get("alt", "")
            if src and "Step" in alt and not self._current_step["ref_image"]:
                self._current_step["ref_image"] = src

    def handle_data(self, data):
        if self._capture_tag:
            self._capture_buffer += data

    def handle_endtag(self, tag):
        if self._capture_tag == "step_number" and tag == "div":
            if self._current_step:
                try:
                    self._current_step["step"] = int(self._capture_buffer.strip())
                except ValueError:
                    pass
            self._capture_tag = None

        elif self._capture_tag == "step_title" and tag == "div":
            if self._current_step:
                self._current_step["title"] = self._capture_buffer.strip()
            self._capture_tag = None

        elif self._capture_tag == "voice_script" and tag == "div":
            if self._current_step:
                self._current_step["voice_script"] = self._capture_buffer.strip()
            self._capture_tag = None

        elif self._capture_tag == "prompt" and tag == "div":
            if self._current_step:
                self._current_step["prompt"] = self._capture_buffer.strip()
            self._capture_tag = None

        # End of step-card: when we encounter the closing pattern
        # We track step completion by checking if we have a title
        if self._in_step_card and self._current_step:
            if (tag == "div" and self._current_step["title"]
                    and self._current_step["prompt"]):
                # Check if this is the right level to close
                pass

    def close(self):
        super().close()
        # Finalize any pending step
        if self._current_step and self._current_step["title"]:
            self.steps.append(self._current_step)

    def _finalize_step(self):
        if self._current_step and self._current_step["title"]:
            self.steps.append(self._current_step)
            self._current_step = None
            self._in_step_card = False


def parse_index_html(html_path):
    """
    Parse index.html and return list of step metadata dicts.

    Uses regex-based extraction for reliability across HTML variations.

    Returns:
        list[dict]: Each dict has keys:
            step (int), title (str), prompt (str),
            voice_script (str), ref_image (str)
    """
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    steps = []

    # Find all step-card blocks
    # Pattern: <!-- STEP N --> followed by step-card div
    step_blocks = re.split(r'<!--\s*STEP\s+\d+\s*-->', html)

    # Also find step numbers
    step_numbers = re.findall(r'<!--\s*STEP\s+(\d+)\s*-->', html)

    for i, step_num_str in enumerate(step_numbers):
        if i + 1 >= len(step_blocks):
            break

        block = step_blocks[i + 1]
        step_num = int(step_num_str)

        # Extract title
        title_match = re.search(
            r'class="step-title"[^>]*>(.*?)</div>', block, re.DOTALL
        )
        title = title_match.group(1).strip() if title_match else ""
        # Clean HTML entities
        title = title.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")

        # Extract voice script (supports voice-N or vo-N)
        voice_match = re.search(
            r'id="(?:voice|vo)-\d+"[^>]*>(.*?)</div>', block, re.DOTALL
        )
        voice_script = voice_match.group(1).strip() if voice_match else ""

        # Extract positive prompt (supports prompt-N or pos-N)
        prompt_match = re.search(
            r'id="(?:prompt|pos)-\d+"[^>]*>(.*?)</div>', block, re.DOTALL
        )
        prompt = prompt_match.group(1).strip() if prompt_match else ""

        # Extract reference image
        img_match = re.search(
            r'<img\s+src="([^"]+)"[^>]*alt="[^"]*Step\s+\d+', block
        )
        ref_image = img_match.group(1) if img_match else ""

        steps.append({
            "step": step_num,
            "title": title,
            "prompt": prompt,
            "voice_script": voice_script,
            "ref_image": ref_image,
        })

    return steps


def find_index_html(product_dir):
    """
    Find index.html in the product directory or its parent.
    The video folder is typically at <product_dir>/video/,
    and index.html is at <product_dir>/index.html.
    """
    import os

    # Check current dir
    candidate = os.path.join(product_dir, "index.html")
    if os.path.isfile(candidate):
        return candidate

    # Check parent dir (if input is the video/ subfolder)
    parent = os.path.dirname(product_dir.rstrip("/"))
    candidate = os.path.join(parent, "index.html")
    if os.path.isfile(candidate):
        return candidate

    return None


def extract_dimensions_from_html(html_path):
    """
    Extract product dimensions (D × R × C cm) from index.html.
    Matches id="dim-value", class="dimension-value", or dimension regex.
    """
    import os
    if not html_path or not os.path.isfile(html_path):
        return None

    try:
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 1. Match id="dim-value"
        m = re.search(r'id=["\']dim-value["\'][^>]*>(.*?)</div>', content, re.DOTALL)
        if m:
            text = m.group(1).strip()
            # Clean HTML tags if any
            text = re.sub(r'<[^>]+>', '', text)
            # Remove leading emoji/prefixes like "📐 Kích thước thực: ~"
            cleaned = re.sub(r'^[📐\s*~Kkích thước thực:\s*~]+', '', text).strip()
            # If it starts with "~", strip it
            cleaned = cleaned.lstrip("~").strip()
            if cleaned:
                return cleaned

        # 2. Match class="dimension-value"
        m = re.search(r'class=["\'][^"\']*dimension-value[^"\']*["\'][^>]*>(.*?)</div>', content, re.DOTALL)
        if m:
            text = re.sub(r'<[^>]+>', '', m.group(1).strip())
            cleaned = re.sub(r'^[📐\s*~Kkích thước thực:\s*~]+', '', text).strip().lstrip("~").strip()
            if cleaned:
                return cleaned

        # 3. Fallback regex for dimensions like 12 cm × 5 cm × 5.5 cm
        m = re.search(r'(\d+[\.,]?\d*\s*cm\s*[×xX]\s*\d+[\.,]?\d*\s*cm\s*[×xX]\s*\d+[\.,]?\d*\s*cm)', content)
        if m:
            return m.group(1).strip()

    except Exception as e:
        print(f"⚠️  Could not extract dimensions from HTML: {e}")

    return None


if __name__ == "__main__":
    import json

    if len(sys.argv) < 2:
        print("Usage: python3 parse_html.py <path_to_index.html>")
        sys.exit(1)

    steps = parse_index_html(sys.argv[1])
    print(json.dumps(steps, indent=2, ensure_ascii=False))
