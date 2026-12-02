#!/usr/bin/env python3
"""Render transparent dual-theme editorial SVG section divider plates."""
from __future__ import annotations

import argparse
import shlex
import sys
import tomllib
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance  # noqa: E402
import qa_typography  # noqa: E402
import svgfont  # noqa: E402

CJK_STACK = "ui-sans-serif, -apple-system, 'PingFang SC', 'Noto Sans CJK SC', sans-serif"


def render_section_svg(
    index: str,
    title: str,
    kicker: str,
    theme: str,
    light: bool,
    acc_dark: str,
    acc_light: str,
) -> str:
    if theme == "instrument":
        ink = "#111315" if light else "#f0f6fc"
        muted = "#57606a" if light else "#9da7b3"
        hairline = "#cfd7df" if light else "#2d333b"
        accent = acc_light if light else acc_dark
        tag = f"[{index}]"
        css = svgfont.embed_font(svgfont.DM_MONO_TTF, tag + kicker, "TTTSecMono", 400, "normal")
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 46" width="840" height="46" role="img">\n'
            f"  <title>{escape(tag + ' ' + title)}</title>\n"
            f"  <style>{css}</style>\n"
            f'  <line x1="0" y1="5" x2="840" y2="5" stroke="{hairline}" stroke-width="1"/>\n'
            f'  <rect x="0" y="21" width="8" height="8" fill="{accent}"/>\n'
            f'  <text x="16" y="30" font-family="\'TTTSecMono\', ui-monospace, Menlo, monospace" font-size="15.5" fill="{accent}">{escape(tag)}</text>\n'
            f'  <text x="64" y="31" font-family="{CJK_STACK}" font-size="20" font-weight="600" fill="{ink}">{escape(title)}</text>\n'
            f'  <text x="840" y="30" text-anchor="end" font-family="\'TTTSecMono\', ui-monospace, Menlo, monospace" font-size="15.5" fill="{muted}">{escape(kicker)}</text>\n'
            f"</svg>\n"
        )

    if theme == "paper":
        ink = "#161614" if light else "#f3f1ec"
        muted = "#59636e" if light else "#9da7b3"
        hairline = "#d0d7de" if light else "#30363d"
        accent = acc_light if light else acc_dark
        sec_num = f"§ {index}"
        css = (
            svgfont.embed_font(svgfont.CRIMSON_ITALIC_TTF, sec_num, "TTTSecSerif", 400, "italic")
            + svgfont.embed_font(svgfont.DM_MONO_TTF, kicker, "TTTSecMono", 400, "normal")
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 52" width="840" height="52" role="img">\n'
            f"  <title>{escape(sec_num + ' ' + title)}</title>\n"
            f"  <style>{css}</style>\n"
            f'  <line x1="0" y1="5" x2="840" y2="5" stroke="{ink}" stroke-opacity="0.75" stroke-width="1.6"/>\n'
            f'  <line x1="0" y1="9" x2="840" y2="9" stroke="{hairline}" stroke-width="0.8"/>\n'
            f'  <line x1="0" y1="5" x2="54" y2="5" stroke="{accent}" stroke-width="2.2"/>\n'
            f'  <text x="0" y="38" font-family="\'TTTSecSerif\', Georgia, serif" font-style="italic" font-size="26" fill="{accent}">{escape(sec_num)}</text>\n'
            f'  <text x="58" y="37" font-family="{CJK_STACK}" font-size="20" font-weight="600" fill="{ink}">{escape(title)}</text>\n'
            f'  <text x="840" y="35" text-anchor="end" font-family="\'TTTSecMono\', ui-monospace, Menlo, monospace" font-size="15.5" letter-spacing="0.8" fill="{muted}">{escape(kicker)}</text>\n'
            f"</svg>\n"
        )

    # monograph (default)
    ink = "#161614" if light else "#f3f1ec"
    muted = "#59636e" if light else "#9da7b3"
    hairline = "#d0d7de" if light else "#30363d"
    accent = acc_light if light else acc_dark
    css = (
        svgfont.embed_font(svgfont.BIG_SHOULDERS_TTF, index, "TTTSecDisp", 700, "normal")
        + svgfont.embed_font(svgfont.DM_MONO_TTF, kicker, "TTTSecMono", 400, "normal")
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 50" width="840" height="50" role="img">\n'
        f"  <title>{escape(index + ' ' + title)}</title>\n"
        f"  <style>{css}</style>\n"
        f'  <line x1="0" y1="6" x2="840" y2="6" stroke="{hairline}" stroke-width="1"/>\n'
        f'  <line x1="0" y1="6" x2="40" y2="6" stroke="{accent}" stroke-width="2.5"/>\n'
        f'  <text x="0" y="38" font-family="\'TTTSecDisp\', \'Helvetica Neue\', sans-serif" font-size="28" font-weight="700" fill="{accent}">{escape(index)}</text>\n'
        f'  <text x="36" y="36" font-family="{CJK_STACK}" font-size="20" font-weight="600" fill="{ink}">{escape(title)}</text>\n'
        f'  <text x="826" y="34" text-anchor="end" font-family="\'TTTSecMono\', ui-monospace, Menlo, monospace" font-size="15.5" letter-spacing="1.0" fill="{muted}">{escape(kicker)}</text>\n'
        f'  <rect x="833" y="26" width="5" height="5" fill="{accent}" transform="rotate(45 835.5 28.5)"/>\n'
        f"</svg>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render editorial SVG section plates from a TOML spec.")
    parser.add_argument("spec", type=Path, help="Input TOML spec with [[sections]] entries.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    parser.add_argument("--repo", type=Path, default=None, help="Repository root for provenance recording.")
    args = parser.parse_args()

    spec_path = args.spec.resolve()
    spec = tomllib.loads(spec_path.read_text(encoding="utf-8"))
    theme = str(spec.get("theme", "monograph")).lower()
    acc_d = str(spec.get("accent_dark", "#ff6b2b" if theme == "instrument" else ("#8fe3c0" if theme == "paper" else "#e0a96d")))
    acc_l = str(spec.get("accent_light", "#d9480f" if theme == "instrument" else ("#1d6a4f" if theme == "paper" else "#9a6700")))

    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for sec in spec.get("sections", []):
        stem = str(sec["stem"])
        index = str(sec["index"])
        title = str(sec["title"])
        kicker = str(sec.get("kicker", ""))
        sec_theme = str(sec.get("theme", theme)).lower()
        sec_acc_d = str(sec.get("accent_dark", acc_d))
        sec_acc_l = str(sec.get("accent_light", acc_l))
        for light, suf in [(False, "dark"), (True, "light")]:
            p = out_dir / f"{stem}-{suf}.svg"
            p.write_text(render_section_svg(index, title, kicker, sec_theme, light, sec_acc_d, sec_acc_l), encoding="utf-8")
            written.append(p)
            for lvl, msg in qa_typography.check_svg_typography(p):
                if lvl == "ERROR":
                    print(f"[{lvl}] {msg}", file=sys.stderr)

    print(f"Wrote {len(written)} section plate SVG(s) to {out_dir}")
    if args.repo and written:
        repo = args.repo.resolve()
        assets_dir = (repo / "assets" / "readme").resolve()
        tracked = [p for p in written if assets_dir in p.parents or assets_dir == p.parent]
        if tracked:
            provenance.record(
                repo,
                tracked,
                cmd="section_plate.py " + " ".join(shlex.quote(a) for a in sys.argv[1:]),
                inputs=[spec_path],
                note=f"section plates ({theme})",
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
