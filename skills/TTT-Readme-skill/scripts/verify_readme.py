#!/usr/bin/env python3
"""Validate README links, Humanizer anti-AI writing rules, surface polarity harmony, and 3-surface QA sheets."""
from __future__ import annotations

import argparse
import base64
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

ASSET_ATTR_RE = re.compile(r'((?:src|srcset)=")(\./assets/[^"?]+)(?:\?v=[0-9a-f]+)?(")')
REL_HREF_RE = re.compile(r'(?:href|src|srcset)="(\./[^"#?]+)')
MD_LINK_RE = re.compile(r'\]\((\./[^)#?]+)')
BADGE_RE = re.compile(r'img\.shields\.io/badge/')

EN_AI_BUZZWORDS = re.compile(
    r"\b("
    r"seamless|seamlessly|effortlessly|publication-grade|monograph-grade|studio-grade|"
    r"monumental|breathtaking|elevate|elevates|delve|delves|empower|empowers|unleash|"
    r"game-changer|cutting-edge|next-gen|synergy|pivotal|testament to"
    r")\b",
    re.IGNORECASE,
)
ZH_AI_BUZZWORDS = re.compile(
    r"(赋能|打造|致力于|旨在|彰显|深耕|全方位|深度融合|闭环|抓手|浑然一体|出版级|杂志级|生态繁荣|未来可期)"
)
BINARY_CLICHE_RE = re.compile(
    r"(not just\b.{1,40}\b(?:it'?s|but)\b|more than just\b|不仅.{1,30}更|不只.{1,30}而是)",
    re.IGNORECASE,
)
META_NOISE_SVG_RE = re.compile(
    r"(DESENSITIZED|AUTHENTIC\s+GITHUB|AUTHENTIC\s+RENDER|FOR\s+ILLUSTRATION|仅供示意|示例标题|占位图)",
    re.IGNORECASE,
)


DETAILS_TAG = re.compile(r'''<(/?)details\b((?:[^>"']|"[^"]*"|'[^']*')*)>''', re.I)
HIDDEN_MAP = re.compile(r"arch-|flow-|topo-|architecture|system\.png|[├└]──|\|[ \t]*(?:模块|目录|路径|Module\b|Directory\b|Path\b)", re.I)


def check_links_and_clutter(root: Path, md_file: Path) -> list[str]:
    issues: list[str] = []
    text = md_file.read_text(encoding="utf-8")

    rel_targets = set(REL_HREF_RE.findall(text)) | set(MD_LINK_RE.findall(text))
    for rel in sorted(rel_targets):
        target = (root / rel).resolve()
        if not target.exists():
            issues.append(f"[{md_file.name}] Missing relative target: {rel}")

    # Track nesting: an open child cannot reveal a map inside a closed ancestor.
    details = []
    for tag in DETAILS_TAG.finditer(text):
        if not tag[1]:
            attrs = re.sub(r'''\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)''', '', tag[2])
            details.append((tag, 'open' in attrs.lower().split()))
        elif details:
            start, is_open = details.pop()
            if not is_open and HIDDEN_MAP.search(text, start.end(), tag.start()):
                line = text.count('\n', 0, start.start()) + 1
                issues.append(f"[{md_file.name}:{line}] Closed <details> hides an architecture visual, tree, or module map. "
                              "Move it onto the page or use <details open>.")

    top_chunk = "\n".join(text.splitlines()[:45])
    badge_count = len(BADGE_RE.findall(top_chunk))
    if badge_count > 5:
        issues.append(f"[{md_file.name}] Too many shields.io badges in header ({badge_count} > 5). Trim filler badges.")

    in_fence = False
    em_dash_count = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or stripped.startswith("<!--"):
            continue

        # Count em dashes outside code fences
        em_dash_count += line.count("—") + line.count("——")

        # Check Humanizer buzzwords & binary clichés
        for m in EN_AI_BUZZWORDS.finditer(line):
            issues.append(f"[{md_file.name}:{lineno}] Humanizer: banned AI buzzword '{m.group(0)}'. Use plain language.")
        for m in ZH_AI_BUZZWORDS.finditer(line):
            issues.append(f"[{md_file.name}:{lineno}] Humanizer: 禁用 AI 套话「{m.group(0)}」，请改用平实表述。")
        for m in BINARY_CLICHE_RE.finditer(line):
            issues.append(f"[{md_file.name}:{lineno}] Humanizer: binary cliché '{m.group(0)}'. State facts directly.")

        if stripped.startswith("|"):
            continue
        backticks = len(re.findall(r"`[^`]+`", line))
        code_tags = len(re.findall(r"<code>.*?</code>", line))
        pills = backticks + code_tags
        if pills > 3:
            issues.append(
                f"[{md_file.name}:{lineno}] High inline-code pill density ({pills} in one line). "
                "Prefer bold or plain prose to avoid gray-pill clutter."
            )

    if em_dash_count > 1:
        issues.append(
            f"[{md_file.name}] Humanizer: excessive em dashes ({em_dash_count} > 1). "
            "Replace '—' / '——' slogan connectors with periods, commas, or colons."
        )

    return issues


def _has_opaque_canvas(svg: ET.Element) -> bool:
    viewbox = svg.get('viewBox', '').replace(',', ' ').split()
    canvas_width = viewbox[2] if len(viewbox) == 4 else svg.get('width', '')

    def length(value: str) -> float:
        try:
            return float(value.strip().removesuffix('px'))
        except ValueError:
            return float('nan')

    def full(value: str) -> bool:
        return length(value[:-1]) >= 100 if value.endswith('%') else length(value) >= 1

    def painted(node: ET.Element, inherited: dict[str, str]) -> bool:
        # Only inspect painted elements, not rects inside masks, clips, or defs.
        tag = node.tag.split('}')[-1]
        if tag not in ('svg', 'g', 'rect'):
            return False
        props = {**inherited, **node.attrib}
        for declaration in node.get('style', '').split(';'):
            key, sep, value = declaration.partition(':')
            if sep:
                props[key.strip()] = value.strip()
        if not full(props.get('opacity', '1')):
            return False
        if tag != 'rect':
            return any(painted(child, {k: props[k] for k in ('fill', 'fill-opacity') if k in props}) for child in node)
        if any(length(props.get(axis, '0').rstrip('%')) != 0 for axis in ('x', 'y')):
            return False
        width = props.get('width', '')
        if not (full(width) if width.endswith('%') else length(width) >= length(canvas_width)):
            return False
        fill = props.get('fill', 'black').lower()
        if fill in ('none', 'transparent') or fill.startswith('url(') or not full(props.get('fill-opacity', '1')):
            return False
        if fill.startswith('#') and len(fill) in (5, 9) and not fill.endswith('f' if len(fill) == 5 else 'ff'):
            return False
        if fill.startswith(('rgba(', 'hsla(')) or '/' in fill:
            alpha = re.search(r'[,/]\s*([.\d]+%?)\s*\)$', fill)
            return bool(alpha and full(alpha[1]))
        return True

    return painted(svg, {})


def check_asset_polarity_and_svg_copy(root: Path) -> list[str]:
    """Check SVG text against Humanizer buzzwords and verify PNG dark/light surface polarity."""
    issues: list[str] = []
    assets_dir = root / "assets" / "readme"
    if not assets_dir.exists():
        return issues

    for svg in sorted(assets_dir.glob("*.svg")):
        content = svg.read_text(encoding="utf-8")
        if svg.name.startswith(('hero-', 'arch-', 'flow-', 'tree-')):
            try:
                if _has_opaque_canvas(ET.fromstring(content)):
                    issues.append(f"[{svg.name}] Opaque canvas <rect> at (0,0). Use a transparent SVG root "
                                  "for Dark, Dark Dimmed (#22272e), and Light themes.")
            except ET.ParseError as exc:
                issues.append(f"[{svg.name}] Invalid SVG: {exc}")
        for lineno, line in enumerate(content.splitlines(), start=1):
            for m in EN_AI_BUZZWORDS.finditer(line):
                issues.append(f"[{svg.name}:{lineno}] Humanizer: banned AI buzzword '{m.group(0)}' inside SVG.")
            for m in ZH_AI_BUZZWORDS.finditer(line):
                issues.append(f"[{svg.name}:{lineno}] Humanizer: SVG 内含 AI 套话「{m.group(0)}」。")
            for m in META_NOISE_SVG_RE.finditer(line):
                issues.append(
                    f"[{svg.name}:{lineno}] Canvas 90/10 rule: construction meta-note '{m.group(0)}' printed on SVG."
                )

    for png in sorted(assets_dir.glob("*.png")):
        im = Image.open(png).convert("RGBA").resize((360, 260), Image.Resampling.BILINEAR)
        pixels = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
        total = len(pixels)
        is_light = png.stem.endswith("-light")
        if not is_light:
            bright_white = sum(1 for r, g, b, a in pixels if a > 200 and r > 232 and g > 232 and b > 232)
            ratio = bright_white / total
            if ratio > 0.12:
                issues.append(
                    f"[{png.name}] Dark-mode poster contains {ratio:.1%} bright white pixels (>12% limit) — "
                    "causes glaring white patches on dark GitHub pages."
                )
        else:
            pitch_black = sum(1 for r, g, b, a in pixels if a > 200 and r < 24 and g < 24 and b < 24)
            ratio = pitch_black / total
            if ratio > 0.14:
                issues.append(
                    f"[{png.name}] Light-mode poster contains {ratio:.1%} pitch-black pixels (>14% limit) — "
                    "causes heavy black bricks on light GitHub pages."
                )
    return issues


def stamp_assets(root: Path, md_file: Path) -> int:
    text = md_file.read_text(encoding="utf-8")

    def _replace(match: re.Match[str]) -> str:
        rel_path = match.group(2)
        asset = root / rel_path
        if not asset.exists():
            raise FileNotFoundError(f"{md_file.name}: missing asset {rel_path}")
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()[:8]
        return f"{match.group(1)}{rel_path}?v={digest}{match.group(3)}"

    stamped, count = ASSET_ATTR_RE.subn(_replace, text)
    if stamped != text:
        md_file.write_text(stamped, encoding="utf-8")
    return count


def render_qa_previews(root: Path, out_dir: Path) -> list[Path]:
    """Composite transparent PNGs onto GitHub Dark (#0d1117), Dark Dimmed (#22272e), and Light (#ffffff)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = root / "assets" / "readme"
    if not assets_dir.exists():
        return []

    generated: list[Path] = []
    for png in sorted(assets_dir.rglob("*.png")):
        im = Image.open(png).convert("RGBA")
        is_light = png.stem.endswith("-light")
        surfaces = [("light", "#ffffff")] if is_light else [("dark", "#0d1117"), ("dimmed", "#22272e")]
        for tag, bg_hex in surfaces:
            pad = 48
            sheet = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), bg_hex)
            sheet.alpha_composite(im, (pad, pad))
            if sheet.width > 1280:
                ratio = 1280 / sheet.width
                sheet = sheet.resize((1280, round(sheet.height * ratio)), Image.Resampling.LANCZOS)
            target = out_dir / f"qa_{png.stem}_{tag}.png"
            sheet.convert("RGB").save(target, optimize=True)
            generated.append(target)

    generated.extend(render_full_readme_pages(root, out_dir))
    return generated


def _offline_badge_uri(url: str) -> str:
    """Replace external shields.io URLs with local SVG data URIs so offline QA renders cleanly."""
    m = re.search(r"img\.shields\.io/badge/([^?]+)", url)
    raw = m.group(1) if m else "badge"
    parts = [p.replace("_", " ") for p in raw.split("-") if p]
    color = "#" + parts[-1] if (parts and re.fullmatch(r"[0-9a-fA-F]{6}", parts[-1])) else "#24292f"
    text = " · ".join(parts[:-1]) if len(parts) > 1 else parts[0]
    w = max(56, round(sum(11 if ord(c) > 127 else 6.6 for c in text)) + 16)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20">'
        f'<rect width="{w}" height="20" rx="2" fill="{color}"/>'
        f'<text x="{w / 2:.1f}" y="14" fill="#fff" text-anchor="middle" '
        f'font-family="Verdana,sans-serif" font-size="11">{text}</text></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def render_full_readme_pages(root: Path, out_dir: Path) -> list[Path]:
    """Render full-page GitHub Dark & Light READMEs (880px) + 480px 3-second squint thumbnails."""
    pandoc = shutil.which("pandoc") or ("/opt/homebrew/bin/pandoc" if Path("/opt/homebrew/bin/pandoc").exists() else None)
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    readme = root / "README.md"
    if not pandoc or not Path(chrome).exists() or not readme.exists():
        return []

    md_raw = readme.read_text(encoding="utf-8")
    outputs: list[Path] = []

    for light, tag in [(False, "dark"), (True, "light")]:
        # Resolve <picture> blocks deterministically for target theme and local file:// URIs
        def _resolve_picture(match: re.Match[str]) -> str:
            block = match.group(0)
            scheme = "light" if light else "dark"
            s_match = re.search(
                rf'<source[^>]*prefers-color-scheme:\s*{scheme}[^>]*srcset="([^"?]+)[^"]*"',
                block,
            )
            img_match = re.search(r'<img[^>]*src="([^"?]+)[^"]*"([^>]*)>', block)
            chosen = s_match.group(1) if s_match else (img_match.group(1) if img_match else "")
            rest = img_match.group(2) if img_match else ' width="100%"'
            uri = (root / chosen).resolve().as_uri() if chosen.startswith("./") else chosen
            return f'<img src="{uri}"{rest}>'

        md_theme = re.sub(r"<picture>.*?</picture>", _resolve_picture, md_raw, flags=re.DOTALL)
        md_theme = re.sub(
            r'https://img\.shields\.io/badge/[^\s")>]+',
            lambda m: _offline_badge_uri(m.group(0)),
            md_theme,
        )
        proc = subprocess.run([pandoc, "-f", "gfm", "-t", "html"], input=md_theme.encode("utf-8"), capture_output=True, check=True)
        body = proc.stdout.decode("utf-8")

        bg = "#ffffff" if light else "#0d1117"
        fg = "#1f2328" if light else "#e6edf3"
        muted = "#59636e" if light else "#8b949e"
        border = "#d1d9e0" if light else "#30363d"
        subtle = "#f6f8fa" if light else "#161b22"
        link = "#0969da" if light else "#58a6ff"

        html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; width: 944px; background: {bg}; color: {fg};
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif; -webkit-font-smoothing: antialiased; }}
.markdown-body {{ width: 880px; margin: 0 auto; padding: 32px 0 48px; font-size: 15px; line-height: 1.6; }}
.markdown-body h1 {{ font-size: 26px; padding-bottom: 10px; border-bottom: 1px solid {border}; margin: 24px 0 16px; }}
.markdown-body p {{ margin: 0 0 14px; }}
.markdown-body a {{ color: {link}; text-decoration: none; }}
.markdown-body img {{ max-width: 100%; height: auto; }}
.markdown-body pre {{ background: {subtle}; border: 1px solid {border}; border-radius: 6px; padding: 14px 16px; font-size: 13px; overflow: hidden; }}
.markdown-body code, .markdown-body samp {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 86%; }}
.markdown-body table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 14px; }}
.markdown-body th, .markdown-body td {{ border: 1px solid {border}; padding: 8px 12px; }}
.markdown-body th {{ background: {subtle}; }}
.markdown-body kbd {{ display: inline-block; padding: 3px 7px; font: 11.5px ui-monospace, Menlo, monospace;
  background: {subtle}; border: 1px solid {border}; border-radius: 5px; color: {fg}; }}
.markdown-body sub {{ color: {muted}; font-size: 83%; }}
.markdown-body hr {{ border: 0; border-top: 1px solid {border}; margin: 24px 0; }}
.markdown-body details {{ border: 1px solid {border}; border-radius: 6px; padding: 8px 14px; margin: 12px 0; background: {subtle}; }}
</style></head><body><article class="markdown-body" id="root">{body}</article></body></html>"""

        with tempfile.TemporaryDirectory(prefix="ttt_qa_page_") as tmp_s:
            tmp = Path(tmp_s)
            prof = tmp / "prof"
            prof.mkdir()
            hfile = tmp / f"page_{tag}.html"
            raw_png = tmp / f"raw_{tag}.png"
            hfile.write_text(html, encoding="utf-8")
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    f"--user-data-dir={prof}",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    "--window-size=944,5200",
                    "--force-device-scale-factor=2",
                    f"--screenshot={raw_png}",
                    hfile.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            im = Image.open(raw_png).convert("RGB")
            # Trim excess solid background at bottom while keeping 64px clean margin
            bg_rgb = (255, 255, 255) if light else (13, 17, 23)
            w_px, h_px = im.size
            # Ignore bottom 180px macOS headless frame strip
            scan_bottom = h_px - 180
            last_content_y = 400
            for y in range(scan_bottom - 1, 200, -4):
                row_diff = any(
                    abs(im.getpixel((x, y))[0] - bg_rgb[0]) > 6
                    or abs(im.getpixel((x, y))[1] - bg_rgb[1]) > 6
                    or abs(im.getpixel((x, y))[2] - bg_rgb[2]) > 6
                    for x in range(80, w_px - 80, 24)
                )
                if row_diff:
                    last_content_y = min(scan_bottom, y + 96)
                    break
            cropped = im.crop((0, 0, w_px, last_content_y))
            p880 = out_dir / f"page_{tag}_880.png"
            cropped.resize((944, round(last_content_y * (944 / w_px))), Image.Resampling.LANCZOS).save(p880, optimize=True)
            p480 = out_dir / f"squint_{tag}_480.png"
            cropped.resize((480, round(last_content_y * (480 / w_px))), Image.Resampling.LANCZOS).save(p480, optimize=True)
            outputs.extend([p880, p480])

    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify README links, Humanizer rules, polarity, and QA sheets.")
    parser.add_argument("repo_root", type=Path, nargs="?", default=Path("."), help="Target repository root.")
    parser.add_argument("--stamp", action="store_true", help="Stamp ./assets/... URLs with ?v=<sha8> content hash.")
    parser.add_argument("--render-qa", type=Path, default=None, help="Directory to output dark/dimmed/light QA PNGs.")
    args = parser.parse_args()

    root = args.repo_root.resolve()
    readme_files = [p for p in [root / "README.md", root / "README.en.md"] if p.exists()]
    if not readme_files:
        print(f"No README.md found in {root}", file=sys.stderr)
        return 1

    if args.stamp:
        for md in readme_files:
            n = stamp_assets(root, md)
            print(f"Stamped {n} asset URL(s) in {md.name}")

    all_issues: list[str] = []
    for md in readme_files:
        all_issues.extend(check_links_and_clutter(root, md))
    all_issues.extend(check_asset_polarity_and_svg_copy(root))

    if args.render_qa:
        qa_files = render_qa_previews(root, args.render_qa.resolve())
        print(f"Rendered {len(qa_files)} QA preview image(s) to {args.render_qa}:")
        for p in qa_files:
            print(f"  - {p}")

    if all_issues:
        print("\nValidation warnings / errors:", file=sys.stderr)
        for item in all_issues:
            print(f"  ! {item}", file=sys.stderr)
        return 1

    print("OK: Links valid, Humanizer copy clean, and dark/light surface polarity harmonious.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
