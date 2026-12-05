#!/usr/bin/env python3
"""Validate README links, Humanizer anti-AI writing rules, typography, geometry, polarity, and QA sheets."""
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_geometry  # noqa: E402
import qa_typography  # noqa: E402

try:
    import provenance  # type: ignore  # noqa: E402
except ImportError:
    provenance = None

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


def check_links_and_clutter(root: Path, md_file: Path) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    text = md_file.read_text(encoding="utf-8")

    rel_targets = set(REL_HREF_RE.findall(text)) | set(MD_LINK_RE.findall(text))
    for rel in sorted(rel_targets):
        target = (root / rel).resolve()
        if not target.exists():
            issues.append(("ERROR", f"[{md_file.name}] Missing relative target: {rel}"))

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
                issues.append((
                    "WARN",
                    f"[{md_file.name}:{line}] Closed <details> hides a diagram, tree, or module table. "
                    "Keep primary architecture visible on load; reserve closed <details> for secondary galleries or appendices.",
                ))

    top_chunk = "\n".join(text.splitlines()[:45])
    badge_count = len(BADGE_RE.findall(top_chunk))
    if badge_count > 5:
        issues.append(("ERROR", f"[{md_file.name}] Too many shields.io badges in header ({badge_count} > 5). Trim filler badges."))

    in_fence = False
    em_dash_count = 0
    para_lines: list[str] = []
    para_start_line = 1

    def _flush_paragraph() -> None:
        nonlocal para_lines
        if not para_lines:
            return
        para = "\n".join(para_lines)
        para_lines = []
        backticks = len(re.findall(r"`[^`]+`", para))
        code_tags = len(re.findall(r"<code>.*?</code>", para, re.S))
        pills = backticks + code_tags
        if pills > 5:
            issues.append((
                "WARN",
                f"[{md_file.name}:{para_start_line}] High inline-code pill density ({pills} > 5 in paragraph). "
                "Consider plain prose or a table if gray pills hurt scanability.",
            ))

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            _flush_paragraph()
            in_fence = not in_fence
            continue
        if in_fence or stripped.startswith("<!--"):
            if in_fence:
                continue
            _flush_paragraph()
            continue

        # Count em dashes outside code fences (collapsed runs like '——' count as 1)
        em_dash_count += len(re.findall(r"—+", line))

        # Check Humanizer buzzwords & binary clichés
        for m in EN_AI_BUZZWORDS.finditer(line):
            issues.append(("ERROR", f"[{md_file.name}:{lineno}] Humanizer: banned AI buzzword '{m.group(0)}'. Use plain language."))
        for m in ZH_AI_BUZZWORDS.finditer(line):
            issues.append(("ERROR", f"[{md_file.name}:{lineno}] Humanizer: 禁用 AI 套话「{m.group(0)}」，请改用平实表述。"))
        for m in BINARY_CLICHE_RE.finditer(line):
            issues.append(("ERROR", f"[{md_file.name}:{lineno}] Humanizer: binary cliché '{m.group(0)}'. State facts directly."))

        if not stripped or stripped.startswith("|"):
            _flush_paragraph()
            continue

        if re.match(r"^(?:[-*]|\d+\.)\s+", stripped) or re.match(r"^<(?:h[1-6]|hr|details|/details|picture|/picture|summary)\b", stripped, re.I):
            _flush_paragraph()
            para_start_line = lineno
            para_lines.append(line)
            if re.match(r"^<(?:h[1-6]|hr|details|/details)\b", stripped, re.I):
                _flush_paragraph()
        else:
            if not para_lines:
                para_start_line = lineno
            para_lines.append(line)

    _flush_paragraph()

    if em_dash_count > 4:
        issues.append((
            "WARN",
            f"[{md_file.name}] Humanizer: frequent em dashes ({em_dash_count} > 4). "
            "Check for AI-style '—' slogan connectors.",
        ))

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


def check_asset_polarity_and_svg_copy(root: Path) -> list[tuple[str, str]]:
    """Check SVG text against Humanizer buzzwords and verify PNG dark/light surface polarity."""
    issues: list[tuple[str, str]] = []
    assets_dir = root / "assets" / "readme"
    if not assets_dir.exists():
        return issues

    for svg in sorted(assets_dir.glob("*.svg")):
        content = svg.read_text(encoding="utf-8")
        try:
            root_el = ET.fromstring(content)
            if root_el.get("data-card") != "true" and _has_opaque_canvas(root_el):
                issues.append((
                    "ERROR",
                    f"[{svg.name}] Opaque full-bleed canvas <rect> at (0,0). Use a transparent SVG root "
                    "for Dark, Dark Dimmed (#22272e), and Light themes (or set data-card='true' if intentional).",
                ))
        except ET.ParseError as exc:
            issues.append(("ERROR", f"[{svg.name}] Invalid SVG: {exc}"))
        for lineno, line in enumerate(content.splitlines(), start=1):
            for m in EN_AI_BUZZWORDS.finditer(line):
                issues.append(("ERROR", f"[{svg.name}:{lineno}] Humanizer: banned AI buzzword '{m.group(0)}' inside SVG."))
            for m in ZH_AI_BUZZWORDS.finditer(line):
                issues.append(("ERROR", f"[{svg.name}:{lineno}] Humanizer: SVG 内含 AI 套话「{m.group(0)}」。"))
            for m in META_NOISE_SVG_RE.finditer(line):
                issues.append((
                    "ERROR",
                    f"[{svg.name}:{lineno}] Canvas 90/10 rule: construction meta-note '{m.group(0)}' printed on SVG.",
                ))
        issues.extend(qa_typography.check_svg_typography(svg))

    for png in sorted(assets_dir.glob("*.png")):
        with Image.open(png) as im:
            issue = qa_geometry.polarity_issue(im, png.stem.endswith("-light"), png.name)
            if issue:
                issues.append(issue)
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


def build_page_html(body: str, light: bool, content_width: int, page_width: int | None = None) -> str:
    pw = page_width if page_width is not None else content_width
    bg = "#ffffff" if light else "#0d1117"
    fg = "#1f2328" if light else "#e6edf3"
    muted = "#59636e" if light else "#8b949e"
    border = "#d1d9e0" if light else "#30363d"
    subtle = "#f6f8fa" if light else "#161b22"
    link = "#0969da" if light else "#58a6ff"
    pad_v = "16px 0 32px" if content_width < 500 else "32px 0 48px"

    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; width: {pw}px; background: {bg}; color: {fg};
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif; -webkit-font-smoothing: antialiased; }}
.markdown-body {{ width: {content_width}px; margin: 0 auto; padding: {pad_v}; font-size: 16px; line-height: 1.5; }}
.markdown-body h1 {{ font-size: 2em; padding-bottom: .3em; border-bottom: 1px solid {border}; margin: 24px 0 16px; }}
.markdown-body h2 {{ font-size: 1.5em; padding-bottom: .3em; border-bottom: 1px solid {border}; margin: 24px 0 16px; }}
.markdown-body p {{ margin: 0 0 16px; }}
.markdown-body a {{ color: {link}; text-decoration: none; }}
.markdown-body img {{ max-width: 100%; height: auto; }}
.markdown-body pre {{ background: {subtle}; border: 1px solid {border}; border-radius: 6px; padding: 14px 16px; font-size: 13.6px; overflow: hidden; }}
.markdown-body code, .markdown-body samp {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 85%; }}
.markdown-body table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 14px; display: table; }}
.markdown-body th, .markdown-body td {{ border: 1px solid {border}; padding: 8px 12px; }}
.markdown-body th {{ background: {subtle}; }}
.markdown-body kbd {{ display: inline-block; padding: 3px 7px; font: 11.5px ui-monospace, Menlo, monospace;
  background: {subtle}; border: 1px solid {border}; border-radius: 5px; color: {fg}; }}
.markdown-body sub {{ color: {muted}; font-size: 83%; }}
.markdown-body hr {{ border: 0; border-top: 1px solid {border}; margin: 24px 0; }}
.markdown-body details {{ border: 1px solid {border}; border-radius: 6px; padding: 8px 14px; margin: 12px 0; background: {subtle}; }}
</style></head><body><article class="markdown-body" id="root">{body}</article></body></html>"""


def render_full_readme_pages(root: Path, out_dir: Path, chrome: str) -> tuple[list[Path], list[tuple[str, str]]]:
    """Render full-page GitHub Dark & Light READMEs (880px + 390px) + 480px squint thumbnails."""
    pandoc = shutil.which("pandoc") or ("/opt/homebrew/bin/pandoc" if Path("/opt/homebrew/bin/pandoc").exists() else None)
    readme = root / "README.md"
    if not pandoc or not readme.exists():
        msg = "pandoc not found; skipped full-page QA renders." if not pandoc else "README.md missing."
        return ([], [("WARN", msg)])

    md_raw = readme.read_text(encoding="utf-8")
    outputs: list[Path] = []
    issues: list[tuple[str, str]] = []

    for light, tag in [(False, "dark"), (True, "light")]:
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

        html_880 = build_page_html(body, light, content_width=880, page_width=944)
        probe_880 = html_880.replace(
            "</body>",
            '<pre id="qa-result" style="display:none"></pre>'
            '<script>'
            'const pre=document.querySelector(".markdown-body pre");'
            'document.getElementById("qa-result").textContent=JSON.stringify({'
            'scrollHeight:document.documentElement.scrollHeight,'
            'firstPreTop:pre?pre.getBoundingClientRect().top:null'
            '});'
            '</script></body>',
        )

        with tempfile.TemporaryDirectory(prefix="ttt_qa_page_") as tmp_s:
            tmp = Path(tmp_s)
            pfile = tmp / f"probe_{tag}.html"
            pfile.write_text(probe_880, encoding="utf-8")
            metrics = qa_geometry.dump_dom_json(chrome, pfile, width=944, height=1200)
            scroll_h = int(metrics.get("scrollHeight", 3200))
            issues.extend(qa_geometry.first_code_block_check(metrics.get("firstPreTop"), tag))

            prof = tmp / "prof"
            prof.mkdir()
            hfile = tmp / f"page_{tag}.html"
            raw_png = tmp / f"raw_{tag}.png"
            hfile.write_text(html_880, encoding="utf-8")
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    f"--user-data-dir={prof}",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    f"--window-size=944,{scroll_h + 200}",
                    "--force-device-scale-factor=2",
                    f"--screenshot={raw_png}",
                    hfile.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            im = Image.open(raw_png).convert("RGB")
            bg_rgb = (255, 255, 255) if light else (13, 17, 23)
            w_px, h_px = im.size
            scan_bottom = h_px - 180
            last_content_y = min(scan_bottom, 400)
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
            issues.extend(qa_geometry.ink_profile_checks(p880, bg_rgb, tag))

        html_390 = build_page_html(body, light, content_width=358, page_width=390)
        ref_issues, ref_png = qa_geometry.check_reflow(out_dir, tag, html_390, chrome=chrome)
        issues.extend(ref_issues)
        if ref_png:
            outputs.append(ref_png)

    return (outputs, issues)


def render_qa_previews(root: Path, out_dir: Path) -> tuple[list[Path], list[tuple[str, str]]]:
    """Composite transparent PNGs and run Chrome-based geometry, polarity, and reflow QA."""
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = root / "assets" / "readme"
    issues: list[tuple[str, str]] = []
    generated: list[Path] = []

    if assets_dir.exists():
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

    chrome = qa_geometry.find_chrome()
    if not chrome:
        issues.append(("WARN", "Chrome not found; skipped geometry, SVG polarity, 390px reflow, and page renders."))
        return (generated, issues)

    svgs = sorted(assets_dir.glob("*.svg")) if assets_dir.exists() else []
    issues.extend(qa_geometry.check_svg_geometry(svgs, chrome=chrome))
    issues.extend(qa_geometry.rasterize_svg_polarity(svgs, chrome=chrome))

    page_outs, page_issues = render_full_readme_pages(root, out_dir, chrome=chrome)
    generated.extend(page_outs)
    issues.extend(page_issues)
    return (generated, issues)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify README links, Humanizer rules, typography, geometry, polarity, and QA sheets.")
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

    all_issues: list[tuple[str, str]] = []
    md_texts: list[str] = []
    for md in readme_files:
        text = md.read_text(encoding="utf-8")
        md_texts.append(text)
        all_issues.extend(check_links_and_clutter(root, md))
        all_issues.extend(qa_typography.check_captions(text, md.name))
        all_issues.extend(qa_typography.check_centering(text, md.name))
        all_issues.extend(qa_typography.check_alt(text, md.name))
        all_issues.extend(qa_typography.check_repetition(root, text, md.name))
        all_issues.extend(qa_typography.check_dhash(root, text, md.name))
        all_issues.extend(qa_typography.check_table_bloat(text, md.name))

    all_issues.extend(check_asset_polarity_and_svg_copy(root))
    if provenance is not None:
        all_issues.extend(provenance.check(root, md_texts))

    if args.render_qa:
        qa_files, qa_issues = render_qa_previews(root, args.render_qa.resolve())
        all_issues.extend(qa_issues)
        print(f"Rendered {len(qa_files)} QA preview image(s) to {args.render_qa}:")
        for p in qa_files:
            print(f"  - {p}")

    errors = [msg for lvl, msg in all_issues if lvl == "ERROR"]
    warns = [msg for lvl, msg in all_issues if lvl != "ERROR"]

    if errors:
        print(f"\nERROR ({len(errors)}):", file=sys.stderr)
        for item in errors:
            print(f"  ! {item}", file=sys.stderr)
    if warns:
        print(f"\nWARN ({len(warns)}):", file=sys.stderr)
        for item in warns:
            print(f"  ~ {item}", file=sys.stderr)

    if errors:
        return 1

    warn_suffix = f" ({len(warns)} warning(s))" if warns else ""
    print(f"OK: Links valid, Humanizer copy clean, and dark/light surface polarity harmonious.{warn_suffix}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
