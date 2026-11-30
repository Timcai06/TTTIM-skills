#!/usr/bin/env python3
"""Render tactile dark/light transparent RGBA exhibition spreads via Headless Chromium.

Why this exists alongside `editorial_panel.py`:
- Uses a real browser typesetting & compositing engine (`--default-background-color=00000000` at `@2x`/`@3x`)
  for optical kerning, mixed CJK/Latin baselines, 1px specular top rims, layered elevation shadows,
  and frameless overlapping compositions without PIL's flat box-paste look.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parents[1]
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "chromium",
    "chromium-browser",
]


def find_browser() -> str:
    for candidate in CHROME_CANDIDATES:
        p = Path(candidate)
        if p.is_absolute() and p.exists():
            return str(p)
        found = shutil.which(candidate)
        if found:
            return found
    raise RuntimeError("No Chromium/Chrome binary found for browser_stage.py")


def font_face_css() -> str:
    bs = (FONTS_DIR / "BigShoulders-Bold.ttf").as_uri()
    cp = (FONTS_DIR / "CrimsonPro-Italic.ttf").as_uri()
    dm = (FONTS_DIR / "DMMono-Regular.ttf").as_uri()
    return f"""
@font-face {{
  font-family: 'BigShoulders';
  src: url('{bs}') format('truetype');
  font-weight: 700;
}}
@font-face {{
  font-family: 'CrimsonProItalic';
  src: url('{cp}') format('truetype');
  font-style: italic;
  font-weight: 400;
}}
@font-face {{
  font-family: 'DMMono';
  src: url('{dm}') format('truetype');
  font-weight: 400;
}}
"""


def base_stage_css(
    light: bool = False,
    css_width: int = 900,
    css_height: int = 620,
    accent_dark: str = "#e0a96d",
    accent_light: str = "#9a6700",
) -> str:
    if light:
        tokens = f"""
  --ink: #181c20;
  --muted: #57606a;
  --subtle: #7d8590;
  --accent: {accent_light};
  --rule: rgba(24, 28, 32, 0.11);
  --paper: #f8fafc;
  --paper-front: #ffffff;
  --border: rgba(24, 28, 32, 0.12);
  --border-strong: rgba(24, 28, 32, 0.18);
  --rim: rgba(255, 255, 255, 0.92);
  --shadow-back: 0 12px 28px rgba(15, 23, 42, 0.07), 0 2px 6px rgba(15, 23, 42, 0.04);
  --shadow-front: 0 26px 58px rgba(15, 23, 42, 0.13), 0 6px 16px rgba(15, 23, 42, 0.06);
"""
    else:
        tokens = f"""
  --ink: #edf2f7;
  --muted: #8b949e;
  --subtle: #636c76;
  --accent: {accent_dark};
  --rule: rgba(230, 237, 243, 0.11);
  --paper: #121821;
  --paper-front: #161e29;
  --border: rgba(255, 255, 255, 0.10);
  --border-strong: rgba(255, 255, 255, 0.16);
  --rim: rgba(255, 255, 255, 0.09);
  --shadow-back: 0 16px 36px rgba(0, 0, 0, 0.42), 0 3px 10px rgba(0, 0, 0, 0.28);
  --shadow-front: 0 30px 68px rgba(0, 0, 0, 0.62), 0 8px 22px rgba(0, 0, 0, 0.40);
"""
    return (
        font_face_css()
        + f"""
:root {{{tokens}}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {css_width}px;
  height: {css_height}px;
  overflow: hidden;
  background: transparent;
  color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  -webkit-font-smoothing: antialiased;
  font-feature-settings: "kern" 1, "liga" 1;
}}
.stage {{
  width: {css_width}px;
  height: {css_height}px;
  padding: 26px 40px 28px;
  position: relative;
}}
.sheet {{
  background: var(--paper);
  border: 1px solid var(--border);
  border-radius: 10px;
  box-shadow: inset 0 1px 0 var(--rim), var(--shadow-back);
  overflow: hidden;
}}
.sheet-front {{
  background: var(--paper-front);
  border: 1px solid var(--border-strong);
  border-radius: 11px;
  box-shadow: inset 0 1px 0 var(--rim), var(--shadow-front);
  overflow: hidden;
}}
.mono {{
  font-family: 'DMMono', ui-monospace, SFMono-Regular, Menlo, monospace;
}}
.serif-italic {{
  font-family: 'CrimsonProItalic', Georgia, serif;
  font-style: italic;
}}
.display {{
  font-family: 'BigShoulders', Impact, sans-serif;
  text-transform: uppercase;
}}
"""
    )


def capture_transparent_html(
    html: str,
    out_png: Path,
    css_width: int = 900,
    css_height: int = 620,
    scale: int = 2,
) -> Path:
    browser = find_browser()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ttt_stage_") as tmp_str:
        tmp = Path(tmp_str)
        profile = tmp / "profile"
        profile.mkdir()
        html_file = tmp / "stage.html"
        raw_png = tmp / "raw.png"
        html_file.write_text(html, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            f"--user-data-dir={profile}",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            f"--window-size={css_width},{css_height + 150}",
            f"--force-device-scale-factor={scale}",
            f"--screenshot={raw_png}",
            html_file.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(raw_png).convert("RGBA").crop((0, 0, css_width * scale, css_height * scale))
        im.save(out_png, optimize=True)
    return out_png


def export_html_pair(
    builder: Callable[[bool], str],
    out_dir: str | Path,
    name: str,
    css_width: int = 900,
    css_height: int = 620,
    scale: int = 2,
) -> tuple[Path, Path]:
    dest = Path(out_dir)
    dark_out = capture_transparent_html(builder(False), dest / f"{name}.png", css_width, css_height, scale)
    light_out = capture_transparent_html(builder(True), dest / f"{name}-light.png", css_width, css_height, scale)
    return dark_out, light_out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render an HTML file to a transparent @2x RGBA PNG.")
    parser.add_argument("html_file", type=Path, help="Input HTML file.")
    parser.add_argument("out_png", type=Path, help="Output RGBA PNG path.")
    parser.add_argument("--width", type=int, default=900, help="CSS viewport width (default: 900 -> 1800px @2x).")
    parser.add_argument("--height", type=int, default=620, help="CSS viewport height.")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (default: 2).")
    args = parser.parse_args()
    capture_transparent_html(
        args.html_file.read_text(encoding="utf-8"),
        args.out_png,
        css_width=args.width,
        css_height=args.height,
        scale=args.scale,
    )
    print(f"Rendered transparent PNG: {args.out_png}")
