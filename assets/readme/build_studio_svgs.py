#!/usr/bin/env python3
"""Bespoke SVG generator for TTTIM-skills: Swiss Atelier Folio Hero + Twin-Track Pipeline Blueprint."""
from __future__ import annotations

import subprocess
import sys
from html import escape
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "skills" / "TTT-Readme-skill" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import provenance  # noqa: E402
import qa_typography  # noqa: E402
import svgfont  # noqa: E402

CJK_STACK = "ui-sans-serif, -apple-system, 'PingFang SC', 'Helvetica Neue', sans-serif"


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "HEAD"


def _cross(x: float, y: float, r: float, col: str) -> str:
    return (
        f'<g stroke="{col}" stroke-width="0.9" opacity="0.7" vector-effect="non-scaling-stroke">'
        f'<line x1="{x - r:.1f}" y1="{y:.1f}" x2="{x + r:.1f}" y2="{y:.1f}"/>'
        f'<line x1="{x:.1f}" y1="{y - r:.1f}" x2="{x:.1f}" y2="{y + r:.1f}"/>'
        f"</g>"
    )


def render_atelier_hero(light: bool) -> str:
    """Bespoke 800x268 Swiss Atelier Folio Header (all text >= 14.5px -> >= 6.5px on 358px mobile)."""
    ink = "#161614" if light else "#f3f1ec"
    muted = "#57606a" if light else "#9da7b3"
    rule = "#d0d7de" if light else "#30363d"
    strong_rule = "#8c959f" if light else "#6e7681"
    brass = "#9a5b13" if light else "#e5a963"
    pine = "#1b664b" if light else "#7cd4b2"

    eb_l = "ATELIER CATALOG · AGENTSKILLS.IO"
    eb_r = "CLAUDE · GEMINI · CODEX · CURSOR"
    t_serif = "TTTIM"
    t_sans = "SKILLS"
    sub = "Craft-obsessed AI agent skills for 1:1 mm XeLaTeX reports & bespoke GitHub READMEs."

    c1_tag, c1_title, c1_meta = "01 · MONOPDF", "Swiss PDF & 1:1 Plots", "XeLaTeX · TikZ · Contours"
    c2_tag, c2_title, c2_meta = "02 · README", "Art-Directed Homepages", "Bespoke SVG · Stage · QA"

    mono_chars = eb_l + eb_r + c1_tag + c1_meta + c2_tag + c2_meta + "npx skills add Timcai06/TTTIM-skills -g"
    disp_chars = "/" + t_sans
    serif_chars = t_serif

    css = (
        svgfont.embed_font(svgfont.DM_MONO_TTF, mono_chars, "AtelierMono", 400, "normal")
        + svgfont.embed_font(svgfont.BIG_SHOULDERS_TTF, disp_chars, "AtelierDisp", 700, "normal")
        + svgfont.embed_font(svgfont.CRIMSON_ITALIC_TTF, serif_chars, "AtelierSerif", 400, "italic")
    )
    mono = "'AtelierMono', ui-monospace, Menlo, monospace"
    disp = "'AtelierDisp', 'Helvetica Neue', sans-serif"
    serif = "'AtelierSerif', Georgia, serif"

    el = [
        _cross(12, 14, 5, strong_rule),
        _cross(788, 14, 5, strong_rule),
        _cross(12, 254, 5, strong_rule),
        _cross(788, 254, 5, strong_rule),
        # Dual-discipline top bar: brass + pine segments
        f'<line x1="24" y1="18" x2="776" y2="18" stroke="{ink}" stroke-opacity="0.78" stroke-width="1.6"/>',
        f'<line x1="24" y1="22" x2="776" y2="22" stroke="{rule}" stroke-width="0.8"/>',
        f'<line x1="24" y1="18" x2="104" y2="18" stroke="{brass}" stroke-width="2.6"/>',
        f'<line x1="108" y1="18" x2="188" y2="18" stroke="{pine}" stroke-width="2.6"/>',
        f'<text x="26" y="42" font-family="{mono}" font-size="14.6" fill="{muted}">{escape(eb_l)}</text>',
        f'<text x="774" y="42" text-anchor="end" font-family="{mono}" font-size="14.6" fill="{muted}">{escape(eb_r)}</text>',
        f'<line x1="24" y1="53" x2="776" y2="53" stroke="{rule}" stroke-width="1"/>',
        # Left title block
        f'<text x="26" y="128" fill="{ink}">'
        f'<tspan font-family="{serif}" font-style="italic" font-size="68" letter-spacing="-1">{escape(t_serif)}</tspan>'
        f'<tspan font-family="{disp}" font-size="68" font-weight="700" fill="{brass}"> / </tspan>'
        f'<tspan font-family="{disp}" font-size="68" font-weight="700" letter-spacing="1">{escape(t_sans)}</tspan>'
        f"</text>",
        f'<text x="26" y="162" font-family="{CJK_STACK}" font-size="17.5" fill="{ink}" fill-opacity="0.88">{escape(sub)}</text>',
        # Divider into Twin-Folio Index Strip
        f'<line x1="24" y1="182" x2="776" y2="182" stroke="{rule}" stroke-width="1"/>',
        f'<line x1="400" y1="182" x2="400" y2="248" stroke="{rule}" stroke-width="1"/>',
        # Discipline 01 (Brass)
        f'<rect x="26" y="196" width="4" height="38" fill="{brass}"/>',
        f'<text x="40" y="210" font-family="{mono}" font-size="14.6" fill="{brass}">{escape(c1_tag)}</text>',
        f'<text x="176" y="210" font-family="{CJK_STACK}" font-size="17.5" font-weight="600" fill="{ink}">{escape(c1_title)}</text>',
        f'<text x="40" y="232" font-family="{mono}" font-size="14.6" fill="{muted}">{escape(c1_meta)}</text>',
        # Discipline 02 (Pine)
        f'<rect x="414" y="196" width="4" height="38" fill="{pine}"/>',
        f'<text x="428" y="210" font-family="{mono}" font-size="14.6" fill="{pine}">{escape(c2_tag)}</text>',
        f'<text x="550" y="210" font-family="{CJK_STACK}" font-size="17.5" font-weight="600" fill="{ink}">{escape(c2_title)}</text>',
        f'<text x="428" y="232" font-family="{mono}" font-size="14.6" fill="{muted}">{escape(c2_meta)}</text>',
        # Bottom double hairline
        f'<line x1="24" y1="248" x2="776" y2="248" stroke="{rule}" stroke-width="0.8"/>',
        f'<line x1="24" y1="252" x2="776" y2="252" stroke="{ink}" stroke-opacity="0.72" stroke-width="1.5"/>',
    ]

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 268" width="800" height="268" role="img">\n'
        "  <title>TTTIM / SKILLS: Swiss XeLaTeX PDF &amp; Art-Directed GitHub README Agent Skills</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + s for s in el)
        + "\n</svg>\n"
    )


def render_pipeline_svg(light: bool, sha: str) -> str:
    """Bespoke 760x316 Twin-Track Studio Pipeline SVG (strictly 14px & 17px, dual brass/pine tracks)."""
    ink = "#161614" if light else "#f3f1ec"
    muted = "#57606a" if light else "#9da7b3"
    rule = "#d0d7de" if light else "#30363d"
    line = "#8c959f" if light else "#6e7681"
    brass = "#9a5b13" if light else "#e5a963"
    pine = "#1b664b" if light else "#7cd4b2"

    all_text = (
        f"FIG. 3 — SINGLE-SOURCE DISTRIBUTION & TWIN CRAFT PIPELINES REV @{sha} "
        "SOURCE & SYNC install.sh / npx skills Claude · Gemini · Codex · Cursor "
        "TRACK 01 · MONOPDF (BRASS) sci_plot.py 1:1 mm vectors XeLaTeX + TikZ PDF + pdftoppm QA "
        "TRACK 02 · README (PINE) Design Brief + Native Palette Bespoke SVG · Stage · Conda verify_readme.py 390/880px "
        f"source · build_studio_svgs.py @{sha}"
    )
    css = svgfont.embed_font(svgfont.DM_MONO_TTF, all_text, "PipeMono", 400, "normal")
    mono = "'PipeMono', ui-monospace, Menlo, monospace"

    def box(x: float, y: float, w: float, h: float, stroke: str, sw: float, title: str, sub: str, badge: str, badge_col: str) -> list[str]:
        return [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{stroke}" stroke-width="{sw:g}"/>',
            f'<text x="{x + 12:.1f}" y="{y + 24:.1f}" font-family="{mono}" font-size="17" font-weight="600" fill="{ink}">{escape(title)}</text>',
            f'<text x="{x + w - 10:.1f}" y="{y + 23:.1f}" text-anchor="end" font-family="{mono}" font-size="14" fill="{badge_col}">{escape(badge)}</text>',
            f'<text x="{x + 12:.1f}" y="{y + 45:.1f}" font-family="{mono}" font-size="14" fill="{muted}">{escape(sub)}</text>',
        ]

    el: list[str] = [
        _cross(10, 10, 5, line),
        _cross(750, 10, 5, line),
        _cross(10, 306, 5, line),
        _cross(750, 306, 5, line),
        f'<line x1="24" y1="16" x2="736" y2="16" stroke="{ink}" stroke-opacity="0.76" stroke-width="1.5"/>',
        f'<line x1="24" y1="20" x2="736" y2="20" stroke="{rule}" stroke-width="0.8"/>',
        f'<text x="24" y="42" font-family="{mono}" font-size="17" font-weight="600" fill="{ink}">FIG. 3 — TWIN CRAFT PIPELINES</text>',
        f'<text x="736" y="42" text-anchor="end" font-family="{mono}" font-size="14" fill="{muted}">AGENTSKILLS.IO · @{escape(sha)}</text>',
        # Left shared source spine (x=24..208, y=72..258)
        f'<rect x="24" y="72" width="184" height="186" fill="none" stroke="{line}" stroke-width="1.2" stroke-dasharray="4 3"/>',
        f'<text x="36" y="98" font-family="{mono}" font-size="14" fill="{muted}">SHARED ENTRY</text>',
        f'<text x="36" y="126" font-family="{mono}" font-size="17" font-weight="600" fill="{ink}">install.sh</text>',
        f'<text x="36" y="148" font-family="{mono}" font-size="14" fill="{muted}">npx skills add</text>',
        f'<line x1="36" y1="166" x2="196" y2="166" stroke="{rule}" stroke-width="1"/>',
        f'<text x="36" y="190" font-family="{mono}" font-size="14" fill="{ink}">Claude · Gemini</text>',
        f'<text x="36" y="212" font-family="{mono}" font-size="14" fill="{ink}">Codex  · Cursor</text>',
        f'<text x="36" y="240" font-family="{mono}" font-size="14" fill="{muted}">4 symlink targets</text>',
        # Track 01 (Brass: MonoPDF) y=72..152
        f'<path d="M208,112 L244,112" fill="none" stroke="{brass}" stroke-width="1.8" marker-end="url(#arr-brass)"/>',
        *box(248, 82, 226, 60, brass, 1.5, "TTT-MonoPDF", "sci_plot.py · 1:1 mm", "01", brass),
        f'<path d="M474,112 L506,112" fill="none" stroke="{brass}" stroke-width="1.8" marker-end="url(#arr-brass)"/>',
        *box(510, 82, 226, 60, brass, 1.5, "XeLaTeX + TikZ", "pdftoppm visual QA", "PDF", brass),
        # Track 02 (Pine: Readme) y=178..258
        f'<path d="M208,218 L244,218" fill="none" stroke="{pine}" stroke-width="1.8" marker-end="url(#arr-pine)"/>',
        *box(248, 188, 226, 60, pine, 1.5, "TTT-Readme", "Brief · Native Palette", "02", pine),
        f'<path d="M474,218 L506,218" fill="none" stroke="{pine}" stroke-width="1.8" marker-end="url(#arr-pine)"/>',
        *box(510, 188, 226, 60, pine, 1.5, "SVG + Stage + QA", "verify_readme 390/880", "MD", pine),
        # Footer legend
        f'<line x1="24" y1="274" x2="736" y2="274" stroke="{rule}" stroke-width="0.8"/>',
        f'<rect x="24" y="286" width="10" height="3" fill="{brass}"/>',
        f'<text x="40" y="292" font-family="{mono}" font-size="14" fill="{muted}">MonoPDF track</text>',
        f'<rect x="168" y="286" width="10" height="3" fill="{pine}"/>',
        f'<text x="184" y="292" font-family="{mono}" font-size="14" fill="{muted}">Readme track</text>',
        f'<text x="736" y="292" text-anchor="end" font-family="{mono}" font-size="14" fill="{muted}">source · build_studio_svgs.py @{escape(sha)}</text>',
    ]

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 316" width="760" height="316" role="img">\n'
        "  <title>TTTIM-skills twin craft pipelines: shared symlink distribution into MonoPDF and Readme toolchains</title>\n"
        f"  <style>{css}</style>\n"
        "  <defs>\n"
        f'    <marker id="arr-brass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
        f'<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{brass}"/></marker>\n'
        f'    <marker id="arr-pine" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
        f'<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{pine}"/></marker>\n'
        "  </defs>\n"
        + "\n".join("  " + s for s in el)
        + "\n</svg>\n"
    )


def main() -> int:
    out = REPO / "assets" / "readme"
    sha = _git_sha()
    written: list[Path] = []
    for light, suf in [(False, "dark"), (True, "light")]:
        hp = out / f"hero-{suf}.svg"
        hp.write_text(render_atelier_hero(light), encoding="utf-8")
        pp = out / f"pipeline-{suf}.svg"
        pp.write_text(render_pipeline_svg(light, sha), encoding="utf-8")
        written.extend([hp, pp])

    for p in written:
        print(f"Wrote {p}")
        for lvl, msg in qa_typography.check_svg_typography(p):
            print(f"  [{lvl}] {msg}")

    provenance.record(
        REPO,
        written,
        cmd="python3 assets/readme/build_studio_svgs.py",
        inputs=[Path(__file__)],
        note="bespoke Swiss Atelier hero & twin-track pipeline SVGs",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
