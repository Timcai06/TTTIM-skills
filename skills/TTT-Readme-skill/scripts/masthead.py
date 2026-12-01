#!/usr/bin/env python3
"""Render declarative TOML masthead specs to transparent dual-theme editorial SVG headers."""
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

SANS_STACK = "-apple-system, BlinkMacSystemFont, 'Helvetica Neue', 'PingFang SC', sans-serif"


def _palette(theme: str, light: bool, acc_dark: str, acc_light: str) -> dict[str, str]:
    if theme == "instrument":
        if light:
            return {"ink": "#111315", "muted": "#57606a", "line": "#8c959f", "hairline": "#cfd7df", "accent": acc_light}
        return {"ink": "#f0f6fc", "muted": "#9da7b3", "line": "#6e7681", "hairline": "#2d333b", "accent": acc_dark}
    # monograph (default)
    if light:
        return {"ink": "#161614", "muted": "#59636e", "line": "#8c959f", "hairline": "#d0d7de", "accent": acc_light}
    return {"ink": "#f3f1ec", "muted": "#9da7b3", "line": "#6e7681", "hairline": "#30363d", "accent": acc_dark}


def _crosshair(x: float, y: float, arm: float, color: str) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.9" opacity="0.65" vector-effect="non-scaling-stroke">'
        f'<line x1="{x - arm:.1f}" y1="{y:.1f}" x2="{x + arm:.1f}" y2="{y:.1f}"/>'
        f'<line x1="{x:.1f}" y1="{y - arm:.1f}" x2="{x:.1f}" y2="{y + arm:.1f}"/>'
        f"</g>"
    )


def _l_bracket(x: float, y: float, dx: int, dy: int, arm: float, color: str, sw: float = 1.4) -> str:
    return (
        f'<path d="M{x + dx * arm:.1f},{y:.1f} L{x:.1f},{y:.1f} L{x:.1f},{y + dy * arm:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{sw:g}" vector-effect="non-scaling-stroke"/>'
    )


def _render_monograph(spec: dict, light: bool) -> str:
    acc_d = str(spec.get("accent_dark", "#e0a96d"))
    acc_l = str(spec.get("accent_light", "#9a6700"))
    p = _palette("monograph", light, acc_d, acc_l)

    t_serif = str(spec.get("title_serif", "PROJECT"))
    t_sep = str(spec.get("title_sep", "/"))
    t_sans = str(spec.get("title_sans", "NAME"))
    subtitle = str(spec.get("subtitle", ""))
    eb_l = str(spec.get("eyebrow_left", ""))
    eb_r = str(spec.get("eyebrow_right", ""))
    colophon = list(spec.get("colophon", []))[:3]
    kpis = list(spec.get("kpis", []))[:4]

    mono_chars = eb_l + eb_r + "".join(str(c.get("label", "")) + str(c.get("value", "")) for c in colophon) + "".join(str(k.get("label", "")) for k in kpis)
    bs_chars = t_sep + t_sans + "".join(str(k.get("value", "")) for k in kpis)
    cp_chars = t_serif

    css = (
        svgfont.embed_font(svgfont.DM_MONO_TTF, mono_chars, "TTTMastMono", 400, "normal")
        + svgfont.embed_font(svgfont.BIG_SHOULDERS_TTF, bs_chars, "TTTMastDisp", 700, "normal")
        + svgfont.embed_font(svgfont.CRIMSON_ITALIC_TTF, cp_chars, "TTTMastSerif", 400, "italic")
    )
    mono = "'TTTMastMono', ui-monospace, Menlo, monospace"
    disp = "'TTTMastDisp', 'Helvetica Neue', sans-serif"
    serif = "'TTTMastSerif', Georgia, serif"

    el: list[str] = [
        _crosshair(12, 12, 5, p["line"]),
        _crosshair(828, 12, 5, p["line"]),
        _crosshair(12, 264, 5, p["line"]),
        _crosshair(828, 264, 5, p["line"]),
    ]
    for tx in range(24, 817, 18):
        th = 5 if (tx - 24) % 90 == 0 else 3
        el.append(f'<line x1="{tx}" y1="{20 - th}" x2="{tx}" y2="20" stroke="{p["hairline"]}" stroke-width="0.8"/>')

    el.extend([
        f'<line x1="24" y1="20" x2="816" y2="20" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<line x1="24" y1="20" x2="96" y2="20" stroke="{p["accent"]}" stroke-width="2"/>',
        f'<text x="28" y="38" font-family="{mono}" font-size="13.5" letter-spacing="1.2" fill="{p["muted"]}">{escape(eb_l)}</text>',
        f'<text x="812" y="38" text-anchor="end" font-family="{mono}" font-size="13.5" letter-spacing="1.2" fill="{p["muted"]}">{escape(eb_r)}</text>',
        f'<line x1="24" y1="48" x2="816" y2="48" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<line x1="532" y1="48" x2="532" y2="204" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<text x="28" y="122" fill="{p["ink"]}">'
        f'<tspan font-family="{serif}" font-style="italic" font-size="68" letter-spacing="-1">{escape(t_serif)}</tspan>'
        f'<tspan font-family="{disp}" font-size="68" font-weight="700" fill="{p["accent"]}"> {escape(t_sep)} </tspan>'
        f'<tspan font-family="{disp}" font-size="68" font-weight="700" letter-spacing="0.5">{escape(t_sans)}</tspan>'
        f"</text>",
        f'<text x="28" y="166" font-family="{SANS_STACK}" font-size="16" fill="{p["muted"]}">{escape(subtitle)}</text>',
    ])

    row_ys = [(72, 91, 103), (122, 141, 153), (172, 191, None)]
    for item, (ly, vy, rule_y) in zip(colophon, row_ys):
        el.append(f'<text x="548" y="{ly}" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(str(item.get("label", "")))}</text>')
        el.append(f'<text x="548" y="{vy}" font-family="{mono}" font-size="13.5" fill="{p["ink"]}">{escape(str(item.get("value", "")))}</text>')
        if rule_y is not None:
            el.append(f'<line x1="548" y1="{rule_y}" x2="812" y2="{rule_y}" stroke="{p["hairline"]}" stroke-width="0.8"/>')

    el.append(f'<line x1="24" y1="204" x2="816" y2="204" stroke="{p["hairline"]}" stroke-width="1"/>')
    if kpis:
        n_k = len(kpis)
        col_w = (816.0 - 24.0) / n_k
        for idx, k in enumerate(kpis):
            if idx > 0:
                vx = 24.0 + idx * col_w
                el.append(f'<line x1="{vx:.1f}" y1="204" x2="{vx:.1f}" y2="262" stroke="{p["hairline"]}" stroke-width="1"/>')
            kx = 24.0 + idx * col_w + 12.0
            el.append(
                f'<text x="{kx:.1f}" y="235" font-family="{disp}" font-size="28" font-weight="700" '
                f'letter-spacing="0.5" fill="{p["ink"]}">{escape(str(k.get("value", "")))}</text>'
            )
            el.append(
                f'<text x="{kx:.1f}" y="253" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(str(k.get("label", "")))}</text>'
            )
    el.append(f'<line x1="24" y1="262" x2="816" y2="262" stroke="{p["hairline"]}" stroke-width="1"/>')

    title_tag = str(spec.get("svg_title", f"{t_serif} {t_sep} {t_sans}: {subtitle}"))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 276" width="840" height="276" role="img">\n'
        f"  <title>{escape(title_tag)}</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + line for line in el)
        + "\n</svg>\n"
    )


def _render_instrument(spec: dict, light: bool) -> str:
    acc_d = str(spec.get("accent_dark", "#ff6b2b"))
    acc_l = str(spec.get("accent_light", "#d9480f"))
    p = _palette("instrument", light, acc_d, acc_l)

    t_left = str(spec.get("title_serif", "PROJECT"))
    t_sep = str(spec.get("title_sep", "/"))
    t_right = str(spec.get("title_sans", "NAME"))
    subtitle = str(spec.get("subtitle", ""))
    eb_l = str(spec.get("eyebrow_left", "SYS // PROJECT"))
    eb_r = str(spec.get("eyebrow_right", "SPEC v1.0"))
    footer_l = str(spec.get("footer_left", ""))
    footer_r = str(spec.get("footer_right", ""))
    kpis = list(spec.get("kpis", []))[:4]

    mono_chars = eb_l + eb_r + subtitle + footer_l + footer_r + "".join(str(k.get("label", "")) for k in kpis)
    bs_chars = t_left + t_sep + t_right + "".join(str(k.get("value", "")) for k in kpis)
    css = (
        svgfont.embed_font(svgfont.DM_MONO_TTF, mono_chars, "TTTMastMono", 400, "normal")
        + svgfont.embed_font(svgfont.BIG_SHOULDERS_TTF, bs_chars, "TTTMastDisp", 700, "normal")
    )
    mono = "'TTTMastMono', ui-monospace, Menlo, monospace"
    disp = "'TTTMastDisp', 'Helvetica Neue', sans-serif"

    el: list[str] = [
        _l_bracket(10, 10, 1, 1, 12, p["line"], 1.4),
        _l_bracket(830, 10, -1, 1, 12, p["line"], 1.4),
        _l_bracket(10, 262, 1, -1, 12, p["line"], 1.4),
        _l_bracket(830, 262, -1, -1, 12, p["line"], 1.4),
        f'<line x1="24" y1="16" x2="816" y2="16" stroke="{p["hairline"]}" stroke-width="1"/>',
    ]
    for tx in range(24, 817, 12):
        maj = (tx - 24) % 60 == 0
        th = 6 if maj else 3
        col = p["line"] if maj else p["hairline"]
        el.append(f'<line x1="{tx}" y1="{16 - th}" x2="{tx}" y2="16" stroke="{col}" stroke-width="0.9"/>')

    el.extend([
        f'<circle cx="30" cy="31.5" r="3.5" fill="{p["accent"]}"/>',
        f'<text x="42" y="36" font-family="{mono}" font-size="13.5" fill="{p["ink"]}">{escape(eb_l)}</text>',
        f'<text x="812" y="36" text-anchor="end" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(eb_r)}</text>',
        f'<line x1="24" y1="48" x2="816" y2="48" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<line x1="528" y1="48" x2="528" y2="196" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<text x="28" y="128" fill="{p["ink"]}" font-family="{disp}" font-size="68" font-weight="700" letter-spacing="0.5">'
        f'{escape(t_left)}<tspan fill="{p["accent"]}"> {escape(t_sep)} </tspan>{escape(t_right)}</text>',
        f'<text x="28" y="168" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(subtitle)}</text>',
        f'<line x1="528" y1="122" x2="816" y2="122" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<line x1="666" y1="48" x2="666" y2="196" stroke="{p["hairline"]}" stroke-width="1"/>',
    ])

    coords = [(544, 58), (680, 58), (544, 132), (680, 132)]
    for k, (cx, cy) in zip(kpis, coords):
        el.append(f'<rect x="{cx - 10}" y="{cy + 4}" width="3" height="12" fill="{p["accent"]}"/>')
        el.append(f'<text x="{cx}" y="{cy + 16}" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(str(k.get("label", "")))}</text>')
        el.append(f'<text x="{cx}" y="{cy + 46}" font-family="{disp}" font-size="24" font-weight="700" fill="{p["ink"]}">{escape(str(k.get("value", "")))}</text>')

    el.extend([
        f'<line x1="24" y1="196" x2="816" y2="196" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<text x="28" y="230" font-family="{mono}" font-size="13.5" fill="{p["ink"]}">{escape(footer_l)}</text>',
        f'<text x="812" y="230" text-anchor="end" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(footer_r)}</text>',
        f'<line x1="24" y1="252" x2="816" y2="252" stroke="{p["hairline"]}" stroke-width="1"/>',
    ])

    title_tag = str(spec.get("svg_title", f"{t_left} {t_sep} {t_right}"))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 272" width="840" height="272" role="img">\n'
        f"  <title>{escape(title_tag)}</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + line for line in el)
        + "\n</svg>\n"
    )


def _render_paper(spec: dict, light: bool) -> str:
    """Top-tier AI conference / Nature Machine Intelligence paper masthead."""
    acc_d = str(spec.get("accent_dark", "#8fe3c0"))
    acc_l = str(spec.get("accent_light", "#1d6a4f"))
    p = _palette("monograph", light, acc_d, acc_l)

    t_serif = str(spec.get("title_serif", "MODEL"))
    t_sep = str(spec.get("title_sep", ":"))
    t_sans = str(spec.get("title_sans", "NAME"))
    subtitle = str(spec.get("subtitle", ""))
    authors = str(spec.get("authors", ""))
    eb_l = str(spec.get("eyebrow_left", "RESEARCH ARTIFACT · PREPRINT 2026"))
    eb_r = str(spec.get("eyebrow_right", "CODE & REPRODUCTION"))
    colophon = list(spec.get("colophon", []))[:3]
    kpis = list(spec.get("kpis", []))[:4]

    mono_chars = (
        eb_l + eb_r + authors
        + "".join(str(c.get("label", "")) + str(c.get("value", "")) for c in colophon)
        + "".join(str(k.get("label", "")) for k in kpis)
    )
    bs_chars = t_sep + t_sans + "".join(str(k.get("value", "")) for k in kpis)
    cp_chars = t_serif

    css = (
        svgfont.embed_font(svgfont.DM_MONO_TTF, mono_chars, "TTTMastMono", 400, "normal")
        + svgfont.embed_font(svgfont.BIG_SHOULDERS_TTF, bs_chars, "TTTMastDisp", 700, "normal")
        + svgfont.embed_font(svgfont.CRIMSON_ITALIC_TTF, cp_chars, "TTTMastSerif", 400, "italic")
    )
    mono = "'TTTMastMono', ui-monospace, Menlo, monospace"
    disp = "'TTTMastDisp', 'Helvetica Neue', sans-serif"
    serif = "'TTTMastSerif', Georgia, serif"

    sep_spaced = f" {t_sep} " if t_sep not in (":", "") else (f"{t_sep} " if t_sep == ":" else " ")

    el: list[str] = [
        _crosshair(12, 12, 5, p["line"]),
        _crosshair(828, 12, 5, p["line"]),
        _crosshair(12, 272, 5, p["line"]),
        _crosshair(828, 272, 5, p["line"]),
        # Iconic academic journal double-rule top bar
        f'<line x1="24" y1="18" x2="816" y2="18" stroke="{p["ink"]}" stroke-opacity="0.78" stroke-width="1.8"/>',
        f'<line x1="24" y1="22" x2="816" y2="22" stroke="{p["hairline"]}" stroke-width="0.8"/>',
        f'<line x1="24" y1="18" x2="112" y2="18" stroke="{p["accent"]}" stroke-width="2.2"/>',
        f'<text x="28" y="40" font-family="{mono}" font-size="13.5" letter-spacing="1.0" fill="{p["muted"]}">{escape(eb_l)}</text>',
        f'<text x="812" y="40" text-anchor="end" font-family="{mono}" font-size="13.5" letter-spacing="1.0" fill="{p["muted"]}">{escape(eb_r)}</text>',
        f'<line x1="24" y1="50" x2="816" y2="50" stroke="{p["hairline"]}" stroke-width="1"/>',
        f'<line x1="532" y1="50" x2="532" y2="210" stroke="{p["hairline"]}" stroke-width="1"/>',
        # Left title + technical subtitle + author/affiliation line
        f'<text x="28" y="120" fill="{p["ink"]}">'
        f'<tspan font-family="{serif}" font-style="italic" font-size="64" letter-spacing="-0.8">{escape(t_serif)}</tspan>'
        f'<tspan font-family="{disp}" font-size="64" font-weight="700" fill="{p["accent"]}">{escape(sep_spaced)}</tspan>'
        f'<tspan font-family="{disp}" font-size="64" font-weight="700" letter-spacing="0.5">{escape(t_sans)}</tspan>'
        f"</text>",
        f'<text x="28" y="158" font-family="{SANS_STACK}" font-size="16" fill="{p["ink"]}" fill-opacity="0.88">{escape(subtitle)}</text>',
    ]
    if authors:
        el.append(f'<text x="28" y="188" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(authors)}</text>')

    row_ys = [(74, 93, 105), (124, 143, 155), (174, 193, None)]
    for item, (ly, vy, rule_y) in zip(colophon, row_ys):
        el.append(f'<text x="548" y="{ly}" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(str(item.get("label", "")))}</text>')
        el.append(f'<text x="548" y="{vy}" font-family="{mono}" font-size="13.5" fill="{p["ink"]}">{escape(str(item.get("value", "")))}</text>')
        if rule_y is not None:
            el.append(f'<line x1="548" y1="{rule_y}" x2="812" y2="{rule_y}" stroke="{p["hairline"]}" stroke-width="0.8"/>')

    # Bottom 4-col empirical KPI bar + double bottom rule
    el.append(f'<line x1="24" y1="210" x2="816" y2="210" stroke="{p["hairline"]}" stroke-width="1"/>')
    if kpis:
        n_k = len(kpis)
        col_w = (816.0 - 24.0) / n_k
        for idx, k in enumerate(kpis):
            if idx > 0:
                vx = 24.0 + idx * col_w
                el.append(f'<line x1="{vx:.1f}" y1="210" x2="{vx:.1f}" y2="266" stroke="{p["hairline"]}" stroke-width="1"/>')
            kx = 24.0 + idx * col_w + 12.0
            el.append(
                f'<text x="{kx:.1f}" y="241" font-family="{disp}" font-size="28" font-weight="700" '
                f'letter-spacing="0.5" fill="{p["ink"]}">{escape(str(k.get("value", "")))}</text>'
            )
            el.append(
                f'<text x="{kx:.1f}" y="259" font-family="{mono}" font-size="13.5" fill="{p["muted"]}">{escape(str(k.get("label", "")))}</text>'
            )
    el.append(f'<line x1="24" y1="268" x2="816" y2="268" stroke="{p["hairline"]}" stroke-width="0.8"/>')
    el.append(f'<line x1="24" y1="272" x2="816" y2="272" stroke="{p["ink"]}" stroke-opacity="0.72" stroke-width="1.5"/>')

    title_tag = str(spec.get("svg_title", f"{t_serif}{sep_spaced}{t_sans}: {subtitle}"))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 284" width="840" height="284" role="img">\n'
        f"  <title>{escape(title_tag)}</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + line for line in el)
        + "\n</svg>\n"
    )


def render_masthead(spec: dict, light: bool) -> str:
    theme = str(spec.get("theme", "monograph")).lower()
    if theme == "instrument":
        return _render_instrument(spec, light)
    if theme == "paper":
        return _render_paper(spec, light)
    return _render_monograph(spec, light)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render declarative TOML masthead spec to dual-theme SVG.")
    parser.add_argument("spec", type=Path, help="Input TOML masthead spec.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    parser.add_argument("--stem", default="hero", help="Output filename stem (default: hero).")
    parser.add_argument("--repo", type=Path, default=None, help="Repository root for provenance recording.")
    args = parser.parse_args()

    spec_path = args.spec.resolve()
    spec = tomllib.loads(spec_path.read_text(encoding="utf-8"))
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    dark_path = out_dir / f"{args.stem}-dark.svg"
    light_path = out_dir / f"{args.stem}-light.svg"
    dark_path.write_text(render_masthead(spec, light=False), encoding="utf-8")
    light_path.write_text(render_masthead(spec, light=True), encoding="utf-8")
    print(f"Wrote {dark_path}")
    print(f"Wrote {light_path}")

    for p in (dark_path, light_path):
        for lvl, msg in qa_typography.check_svg_typography(p):
            print(f"[{lvl}] {msg}", file=sys.stderr)

    if args.repo:
        repo = args.repo.resolve()
        assets_dir = (repo / "assets" / "readme").resolve()
        if assets_dir in dark_path.parents or assets_dir == dark_path.parent:
            provenance.record(
                repo,
                [dark_path, light_path],
                cmd="masthead.py " + " ".join(shlex.quote(a) for a in sys.argv[1:]),
                inputs=[spec_path],
                note=f"masthead ({spec.get('theme', 'monograph')})",
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
