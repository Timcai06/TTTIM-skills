#!/usr/bin/env python3
"""Validate README links, Humanizer anti-AI writing rules, surface polarity harmony, and 3-surface QA sheets."""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path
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


def check_links_and_clutter(root: Path, md_file: Path) -> list[str]:
    issues: list[str] = []
    text = md_file.read_text(encoding="utf-8")

    rel_targets = set(REL_HREF_RE.findall(text)) | set(MD_LINK_RE.findall(text))
    for rel in sorted(rel_targets):
        target = (root / rel).resolve()
        if not target.exists():
            issues.append(f"[{md_file.name}] Missing relative target: {rel}")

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


def check_asset_polarity_and_svg_copy(root: Path) -> list[str]:
    """Check SVG text against Humanizer buzzwords and verify PNG dark/light surface polarity."""
    issues: list[str] = []
    assets_dir = root / "assets" / "readme"
    if not assets_dir.exists():
        return issues

    for svg in sorted(assets_dir.glob("*.svg")):
        content = svg.read_text(encoding="utf-8")
        if svg.name.startswith("hero-") and re.search(r'<rect[^>]+width="840"[^>]+fill="#[0-9a-fA-F]{6}"', content):
            issues.append(
                f"[{svg.name}] Hero SVG has a hardcoded opaque canvas <rect>. "
                "Use a transparent SVG root so it blends into Dark, Dark Dimmed (#22272e), and Light themes."
            )
        for lineno, line in enumerate(content.splitlines(), start=1):
            for m in EN_AI_BUZZWORDS.finditer(line):
                issues.append(f"[{svg.name}:{lineno}] Humanizer: banned AI buzzword '{m.group(0)}' inside SVG.")
            for m in ZH_AI_BUZZWORDS.finditer(line):
                issues.append(f"[{svg.name}:{lineno}] Humanizer: SVG 内含 AI 套话「{m.group(0)}」。")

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

    return generated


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
