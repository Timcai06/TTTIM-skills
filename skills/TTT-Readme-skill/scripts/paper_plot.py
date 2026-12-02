#!/usr/bin/env python3
"""Render publication-grade dual-theme SVG scientific plots (Pareto, ablation dots) & academic Markdown tables.

Uses the restrained scientific survey palette shared with `TTT-MonoPDF-skill/scripts/sci_plot.py`:
- Light (academic): `#1B1D1C` ink, `#1D6A4F` pine primary, `#2878A5` steel secondary, `#C26D27` ochre focal accent.
- Dark: `#EDF2F7` ink, `#8FE3C0` mint primary, `#80BCE1` sky secondary, `#E8A25C` amber focal accent.
Runs with Python stdlib only + bundled DM Mono WOFF2 subset embedding via `svgfont.py`.
"""
from __future__ import annotations

import argparse
import json
import math
import shlex
import subprocess
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance  # noqa: E402
import qa_typography  # noqa: E402
import svgfont  # noqa: E402

MONO_STACK = "'TTTMono', ui-monospace, Menlo, monospace"


def _palette(light: bool, data: dict | None = None) -> dict[str, str]:
    d = data or {}
    if light:
        return {
            "ink": "#1b1d1c",
            "muted": "#5a626a",
            "primary": str(d.get("primary_light", "#1d6a4f")),
            "secondary": str(d.get("secondary_light", "#2878a5")),
            "accent": str(d.get("accent_light", "#c26d27")),
            "line": "#6e777f",
            "grid": "#d8dee4",
            "surface": "#ffffff",
        }
    return {
        "ink": "#edf2f7",
        "muted": "#a6b0bb",
        "primary": str(d.get("primary_dark", "#8fe3c0")),
        "secondary": str(d.get("secondary_dark", "#80bce1")),
        "accent": str(d.get("accent_dark", "#e8a25c")),
        "line": "#778493",
        "grid": "#344150",
        "surface": "#0d1117",
    }


def _git_head_short(repo: Path | None) -> str:
    if not repo:
        return "HEAD"
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return proc.stdout.strip() or "HEAD"
    except Exception:
        return "HEAD"


def _crosshair(x: float, y: float, arm: float, color: str) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.9" opacity="0.65" vector-effect="non-scaling-stroke">'
        f'<line x1="{x - arm:.1f}" y1="{y:.1f}" x2="{x + arm:.1f}" y2="{y:.1f}"/>'
        f'<line x1="{x:.1f}" y1="{y - arm:.1f}" x2="{x:.1f}" y2="{y + arm:.1f}"/>'
        f"</g>"
    )


def _reticle(cx: float, cy: float, r: float, color: str) -> str:
    """Swisstopo-inspired 4-corner L-bracket SurveyReticle highlighting the focal operating point."""
    a = 4.5
    parts = [
        f'<path d="M{cx - r + a:.1f},{cy - r:.1f} L{cx - r:.1f},{cy - r:.1f} L{cx - r:.1f},{cy - r + a:.1f}" fill="none" stroke="{color}" stroke-width="1.35" vector-effect="non-scaling-stroke"/>',
        f'<path d="M{cx + r - a:.1f},{cy - r:.1f} L{cx + r:.1f},{cy - r:.1f} L{cx + r:.1f},{cy - r + a:.1f}" fill="none" stroke="{color}" stroke-width="1.35" vector-effect="non-scaling-stroke"/>',
        f'<path d="M{cx - r + a:.1f},{cy + r:.1f} L{cx - r:.1f},{cy + r:.1f} L{cx - r:.1f},{cy + r - a:.1f}" fill="none" stroke="{color}" stroke-width="1.35" vector-effect="non-scaling-stroke"/>',
        f'<path d="M{cx + r - a:.1f},{cy + r:.1f} L{cx + r:.1f},{cy + r:.1f} L{cx + r:.1f},{cy + r - a:.1f}" fill="none" stroke="{color}" stroke-width="1.35" vector-effect="non-scaling-stroke"/>',
    ]
    return "".join(parts)


def _nice_ticks(lo: float, hi: float, count: int = 5) -> list[float]:
    if hi <= lo:
        return [lo]
    span = hi - lo
    raw_step = span / max(1, count - 1)
    mag = 10 ** math.floor(math.log10(raw_step))
    norm = raw_step / mag
    step = (1 if norm <= 1.2 else (2 if norm <= 2.5 else (5 if norm <= 6 else 10))) * mag
    start = math.floor(lo / step) * step
    ticks: list[float] = []
    cur = start
    while cur <= hi + step * 1e-6:
        if cur >= lo - step * 1e-6:
            ticks.append(round(cur, 6))
        cur += step
    return ticks or [lo, hi]


def _fmt_num(val: float) -> str:
    if abs(val - round(val)) < 1e-6:
        return f"{int(round(val))}"
    if abs(val) >= 100:
        return f"{val:.0f}"
    if abs(val) >= 10:
        return f"{val:.1f}"
    return f"{val:.2f}".rstrip("0").rstrip(".")


def _pareto_front(points: list[dict], x_lower_better: bool, y_higher_better: bool) -> list[dict]:
    def _dom(a: dict, b: dict) -> bool:
        ax, ay = float(a["x"]), float(a["y"])
        bx, by = float(b["x"]), float(b["y"])
        better_x = (ax <= bx) if x_lower_better else (ax >= bx)
        better_y = (ay >= by) if y_higher_better else (ay <= by)
        strict = ((ax < bx) if x_lower_better else (ax > bx)) or ((ay > by) if y_higher_better else (ay < by))
        return better_x and better_y and strict

    front = [p for i, p in enumerate(points) if not any(_dom(q, p) for j, q in enumerate(points) if i != j)]
    front.sort(key=lambda d: float(d["x"]))
    return front


def render_pareto(data: dict, light: bool, sha: str) -> str:
    """Render a 2D scientific Pareto frontier / trade-off curve SVG (sizes strictly 14px & 17px)."""
    p = _palette(light, data)
    w, h = 760, 410
    pad_l, pad_r, pad_t, pad_b = 86.0, 34.0, 68.0, 86.0
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b

    pts = list(data.get("points", []))
    if not pts:
        raise ValueError("Pareto JSON requires non-empty 'points' list.")

    x_lower_better = bool(data.get("x_lower_better", True))
    y_higher_better = bool(data.get("y_higher_better", True))
    xs = [float(d["x"]) for d in pts]
    ys = [float(d["y"]) for d in pts]
    x_span = max(1e-6, max(xs) - min(xs))
    y_span = max(1e-6, max(ys) - min(ys))
    xmin = float(data.get("xmin", min(xs) - x_span * 0.14))
    xmax = float(data.get("xmax", max(xs) + x_span * 0.14))
    ymin = float(data.get("ymin", min(ys) - y_span * 0.16))
    ymax = float(data.get("ymax", max(ys) + y_span * 0.16))

    def sx(v: float) -> float:
        return pad_l + (v - xmin) / max(1e-9, xmax - xmin) * pw

    def sy(v: float) -> float:
        return pad_t + ph - (v - ymin) / max(1e-9, ymax - ymin) * ph

    title_l = str(data.get("plate", "FIG. 3 — PARETO FRONTIER"))
    title_r = str(data.get("rev", f"N={len(pts)} · REV @{sha}")).replace("{sha}", sha)
    x_label = str(data.get("x_label", "Latency (ms) ↓"))
    y_label = str(data.get("y_label", "Score (%) ↑"))
    source_txt = f"source · {str(data.get('source', 'results.json')).replace('{sha}', sha)}"

    el: list[str] = [
        _crosshair(10, 10, 5, p["line"]),
        _crosshair(w - 10, 10, 5, p["line"]),
        _crosshair(10, h - 10, 5, p["line"]),
        _crosshair(w - 10, h - 10, 5, p["line"]),
        # Academic double-rule header
        f'<line x1="24" y1="16" x2="{w - 24}" y2="16" stroke="{p["ink"]}" stroke-opacity="0.78" stroke-width="1.6"/>',
        f'<line x1="24" y1="20" x2="{w - 24}" y2="20" stroke="{p["grid"]}" stroke-width="0.8"/>',
        f'<text x="24" y="42" font-family="{MONO_STACK}" font-size="17" font-weight="500" fill="{p["ink"]}">{escape(title_l)}</text>',
        f'<text x="{w - 24}" y="42" text-anchor="end" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(title_r)}</text>',
    ]
    chars = [title_l, title_r, x_label, y_label, source_txt, "Pareto frontier", "Ours", "Baseline"]

    # Grid & ticks
    for tx in _nice_ticks(xmin, xmax, 5):
        if tx < xmin or tx > xmax:
            continue
        gx = sx(tx)
        lbl = _fmt_num(tx)
        chars.append(lbl)
        el.append(f'<line x1="{gx:.1f}" y1="{pad_t:.1f}" x2="{gx:.1f}" y2="{pad_t + ph:.1f}" stroke="{p["grid"]}" stroke-width="0.75" vector-effect="non-scaling-stroke"/>')
        el.append(f'<line x1="{gx:.1f}" y1="{pad_t + ph:.1f}" x2="{gx:.1f}" y2="{pad_t + ph + 5:.1f}" stroke="{p["line"]}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
        el.append(f'<text x="{gx:.1f}" y="{pad_t + ph + 20:.1f}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(lbl)}</text>')

    for ty in _nice_ticks(ymin, ymax, 5):
        if ty < ymin or ty > ymax:
            continue
        gy = sy(ty)
        lbl = _fmt_num(ty)
        chars.append(lbl)
        el.append(f'<line x1="{pad_l:.1f}" y1="{gy:.1f}" x2="{pad_l + pw:.1f}" y2="{gy:.1f}" stroke="{p["grid"]}" stroke-width="0.75" vector-effect="non-scaling-stroke"/>')
        el.append(f'<line x1="{pad_l - 5:.1f}" y1="{gy:.1f}" x2="{pad_l:.1f}" y2="{gy:.1f}" stroke="{p["line"]}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
        el.append(f'<text x="{pad_l - 10:.1f}" y="{gy + 5:.1f}" text-anchor="end" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(lbl)}</text>')

    # L-shaped academic spines (left + bottom only)
    el.append(f'<line x1="{pad_l:.1f}" y1="{pad_t:.1f}" x2="{pad_l:.1f}" y2="{pad_t + ph:.1f}" stroke="{p["line"]}" stroke-width="1.15" vector-effect="non-scaling-stroke"/>')
    el.append(f'<line x1="{pad_l:.1f}" y1="{pad_t + ph:.1f}" x2="{pad_l + pw:.1f}" y2="{pad_t + ph:.1f}" stroke="{p["line"]}" stroke-width="1.15" vector-effect="non-scaling-stroke"/>')

    # Axis titles
    el.append(f'<text x="{pad_l + pw / 2:.1f}" y="{pad_t + ph + 44:.1f}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" fill="{p["ink"]}">{escape(x_label)}</text>')
    el.append(
        f'<text x="24" y="{pad_t + ph / 2:.1f}" text-anchor="middle" transform="rotate(-90 24 {pad_t + ph / 2:.1f})" '
        f'font-family="{MONO_STACK}" font-size="14" fill="{p["ink"]}">{escape(y_label)}</text>'
    )

    # Pareto frontier line
    front = _pareto_front(pts, x_lower_better, y_higher_better)
    if len(front) >= 2:
        d_str = " ".join(f"{'M' if i == 0 else 'L'}{sx(float(fp['x'])):.1f},{sy(float(fp['y'])):.1f}" for i, fp in enumerate(front))
        el.append(f'<path d="{d_str}" fill="none" stroke="{p["primary"]}" stroke-width="1.8" stroke-dasharray="5 3" vector-effect="non-scaling-stroke"/>')

    # Scatter points + callouts
    for pt in pts:
        cx, cy = sx(float(pt["x"])), sy(float(pt["y"]))
        is_ours = bool(pt.get("ours"))
        lbl = str(pt.get("label", ""))
        if is_ours:
            el.append(_reticle(cx, cy, 11.0, p["accent"]))
            el.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{p["accent"]}"/>')
        else:
            el.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.8" fill="{p["surface"]}" stroke="{p["secondary"]}" stroke-width="1.5"/>')
        if lbl:
            chars.append(lbl)
            dx = float(pt.get("dx", 12 if cx < pad_l + pw * 0.72 else -12))
            dy = float(pt.get("dy", -12 if cy > pad_t + 34 else 20))
            anchor = "start" if dx >= 0 else "end"
            el.append(
                f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" '
                f'font-family="{MONO_STACK}" font-size="14" font-weight="{500 if is_ours else 400}" '
                f'fill="{p["accent"] if is_ours else p["ink"]}">{escape(lbl)}</text>'
            )

    # Bottom legend + source stamp
    ly = h - 18.0
    lx = 24.0
    if len(front) >= 2:
        el.append(f'<line x1="{lx:.1f}" y1="{ly - 4:.1f}" x2="{lx + 22:.1f}" y2="{ly - 4:.1f}" stroke="{p["primary"]}" stroke-width="1.8" stroke-dasharray="5 3"/>')
        el.append(f'<text x="{lx + 28:.1f}" y="{ly:.1f}" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">Pareto frontier</text>')
        lx += 172.0
    el.append(f'<circle cx="{lx + 4:.1f}" cy="{ly - 4:.1f}" r="4" fill="{p["accent"]}"/>')
    el.append(f'<text x="{lx + 14:.1f}" y="{ly:.1f}" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">Ours</text>')
    lx += 68.0
    el.append(f'<circle cx="{lx + 4:.1f}" cy="{ly - 4:.1f}" r="3.8" fill="{p["surface"]}" stroke="{p["secondary"]}" stroke-width="1.5"/>')
    el.append(f'<text x="{lx + 14:.1f}" y="{ly:.1f}" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">Baseline</text>')
    el.append(f'<text x="{w - 24}" y="{ly:.1f}" text-anchor="end" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(source_txt)}</text>')

    css = svgfont.embed_css("".join(chars))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"  <title>{escape(title_l)}</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + line for line in el)
        + "\n</svg>\n"
    )


def render_bars(data: dict, light: bool, sha: str) -> str:
    """Render a Nature/Distill Cleveland dot-and-stem ablation chart SVG (14px & 17px only)."""
    p = _palette(light, data)
    rows = list(data.get("rows", []))
    if not rows:
        raise ValueError("Bars JSON requires non-empty 'rows' list.")

    w = 760
    row_h = 38.0
    pad_t = 68.0
    pad_b = 64.0
    h = int(math.ceil(pad_t + len(rows) * row_h + pad_b))

    max_lbl_w = max(svgfont.text_width(str(r["label"]), 14.0) for r in rows)
    x_plot0 = max(180.0, min(280.0, 28.0 + max_lbl_w + 18.0))
    x_plot1 = w - 126.0
    pw = x_plot1 - x_plot0

    vals = [float(r["value"]) for r in rows]
    stds = [float(r.get("std", 0.0) or 0.0) for r in rows]
    lo_raw = min(v - s for v, s in zip(vals, stds))
    hi_raw = max(v + s for v, s in zip(vals, stds))
    baseline_v = float(data.get("baseline", min(0.0, lo_raw)))
    xmin = float(data.get("xmin", min(baseline_v, lo_raw) - max(1e-6, hi_raw - lo_raw) * 0.12))
    xmax = float(data.get("xmax", max(baseline_v, hi_raw) + max(1e-6, hi_raw - lo_raw) * 0.12))
    unit = str(data.get("unit", ""))

    def sx(v: float) -> float:
        return x_plot0 + (v - xmin) / max(1e-9, xmax - xmin) * pw

    title_l = str(data.get("plate", "FIG. 4 — ABLATION STUDY"))
    title_r = str(data.get("rev", f"METRIC: {data.get('metric', 'SCORE')} · @{sha}")).replace("{sha}", sha)
    source_txt = f"source · {str(data.get('source', 'ablation.json')).replace('{sha}', sha)}"

    el: list[str] = [
        _crosshair(10, 10, 5, p["line"]),
        _crosshair(w - 10, 10, 5, p["line"]),
        _crosshair(10, h - 10, 5, p["line"]),
        _crosshair(w - 10, h - 10, 5, p["line"]),
        f'<line x1="24" y1="16" x2="{w - 24}" y2="16" stroke="{p["ink"]}" stroke-opacity="0.78" stroke-width="1.6"/>',
        f'<line x1="24" y1="20" x2="{w - 24}" y2="20" stroke="{p["grid"]}" stroke-width="0.8"/>',
        f'<text x="24" y="42" font-family="{MONO_STACK}" font-size="17" font-weight="500" fill="{p["ink"]}">{escape(title_l)}</text>',
        f'<text x="{w - 24}" y="42" text-anchor="end" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(title_r)}</text>',
    ]
    chars = [title_l, title_r, source_txt, unit, "±"]

    y_bot = pad_t + len(rows) * row_h
    for tx in _nice_ticks(xmin, xmax, 5):
        if tx < xmin or tx > xmax:
            continue
        gx = sx(tx)
        lbl = _fmt_num(tx) + unit
        chars.append(lbl)
        el.append(f'<line x1="{gx:.1f}" y1="{pad_t - 6:.1f}" x2="{gx:.1f}" y2="{y_bot:.1f}" stroke="{p["grid"]}" stroke-width="0.75" vector-effect="non-scaling-stroke"/>')
        el.append(f'<text x="{gx:.1f}" y="{y_bot + 18:.1f}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(lbl)}</text>')

    bx = sx(baseline_v)
    el.append(f'<line x1="{bx:.1f}" y1="{pad_t - 6:.1f}" x2="{bx:.1f}" y2="{y_bot:.1f}" stroke="{p["line"]}" stroke-width="1.15" stroke-dasharray="3 3" vector-effect="non-scaling-stroke"/>')

    for i, r in enumerate(rows):
        cy = pad_t + i * row_h + row_h / 2.0
        lbl = str(r["label"])
        val = float(r["value"])
        std = float(r.get("std", 0.0) or 0.0)
        is_ours = bool(r.get("ours"))
        vx = sx(val)
        col = p["accent"] if is_ours else p["primary"]
        readout = f"{_fmt_num(val)}{unit}" + (f" ±{_fmt_num(std)}" if std > 0 else "")
        chars.extend([lbl, readout])

        el.append(f'<line x1="{x_plot0:.1f}" y1="{cy:.1f}" x2="{x_plot1:.1f}" y2="{cy:.1f}" stroke="{p["grid"]}" stroke-width="0.6" opacity="0.65" vector-effect="non-scaling-stroke"/>')
        el.append(f'<text x="{x_plot0 - 14:.1f}" y="{cy + 5:.1f}" text-anchor="end" font-family="{MONO_STACK}" font-size="14" font-weight="{500 if is_ours else 400}" fill="{p["ink"] if is_ours else p["muted"]}">{escape(lbl)}</text>')
        el.append(f'<line x1="{bx:.1f}" y1="{cy:.1f}" x2="{vx:.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="{2.4 if is_ours else 1.6}" vector-effect="non-scaling-stroke"/>')
        if std > 0:
            ex0, ex1 = sx(val - std), sx(val + std)
            el.append(f'<line x1="{ex0:.1f}" y1="{cy:.1f}" x2="{ex1:.1f}" y2="{cy:.1f}" stroke="{p["ink"]}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>')
            el.append(f'<line x1="{ex0:.1f}" y1="{cy - 4:.1f}" x2="{ex0:.1f}" y2="{cy + 4:.1f}" stroke="{p["ink"]}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>')
            el.append(f'<line x1="{ex1:.1f}" y1="{cy - 4:.1f}" x2="{ex1:.1f}" y2="{cy + 4:.1f}" stroke="{p["ink"]}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>')
        if is_ours:
            el.append(f'<circle cx="{vx:.1f}" cy="{cy:.1f}" r="5.0" fill="{col}"/>')
        else:
            el.append(f'<circle cx="{vx:.1f}" cy="{cy:.1f}" r="4.2" fill="{p["surface"]}" stroke="{col}" stroke-width="1.7"/>')
        el.append(f'<text x="{w - 24}" y="{cy + 5:.1f}" text-anchor="end" font-family="{MONO_STACK}" font-size="14" font-weight="{500 if is_ours else 400}" fill="{p["accent"] if is_ours else p["ink"]}">{escape(readout)}</text>')

    el.append(f'<text x="{w - 24}" y="{h - 14:.1f}" text-anchor="end" font-family="{MONO_STACK}" font-size="14" fill="{p["muted"]}">{escape(source_txt)}</text>')
    css = svgfont.embed_css("".join(chars))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"  <title>{escape(title_l)}</title>\n"
        f"  <style>{css}</style>\n"
        + "\n".join("  " + line for line in el)
        + "\n</svg>\n"
    )


def render_academic_table(data: dict) -> str:
    """Emit a verified academic Markdown results table (bold best, italic second-best, ↑/↓ arrows)."""
    metrics = list(data.get("metrics", []))
    rows = list(data.get("rows", []))
    if not metrics or not rows:
        raise ValueError("Table JSON requires non-empty 'metrics' and 'rows'.")

    best_second: dict[str, tuple[float | None, float | None]] = {}
    for m in metrics:
        k = m["key"]
        hib = bool(m.get("higher_is_better", True))
        vals = sorted(
            {float(r["values"][k]) for r in rows if k in r.get("values", {}) and r["values"][k] is not None},
            reverse=hib,
        )
        best_second[k] = (vals[0] if len(vals) >= 1 else None, vals[1] if len(vals) >= 2 else None)

    headers = ["Method"] + [
        f"{m['label']} {'↑' if m.get('higher_is_better', True) else '↓'}" for m in metrics
    ]
    aligns = [":---"] + ["---:" for _ in metrics]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]
    for r in rows:
        method = f"**{r['method']}**" if r.get("ours") else str(r["method"])
        cells = [method]
        for m in metrics:
            k = m["key"]
            v = r.get("values", {}).get(k)
            if v is None:
                cells.append("—")
                continue
            fv = float(v)
            dec = m.get("decimals")
            s = f"{fv:.{dec}f}" if isinstance(dec, int) else _fmt_num(fv)
            std = r.get("std", {}).get(k)
            if std is not None:
                s_std = f"{float(std):.{dec}f}" if isinstance(dec, int) else _fmt_num(float(std))
                s = f"{s} ± {s_std}"
            best_v, sec_v = best_second[k]
            if best_v is not None and abs(fv - best_v) < 1e-9:
                s = f"**{s}**"
            elif sec_v is not None and abs(fv - sec_v) < 1e-9:
                s = f"*{s}*"
            cells.append(s)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Render academic paper SVG charts (pareto, bars) and verified Markdown tables from JSON.")
    sub = parser.add_subparsers(dest="kind", required=True)

    for name, help_txt in [("pareto", "2D Pareto frontier SVG pair"), ("bars", "Cleveland dot-and-stem ablation SVG pair")]:
        sp = sub.add_parser(name, help=help_txt)
        sp.add_argument("data", type=Path, help="Input JSON data file.")
        sp.add_argument("--out", type=Path, required=True, help="Output directory.")
        sp.add_argument("--stem", required=True, help="Output filename stem (writes <stem>-dark/light.svg).")
        sp.add_argument("--repo", type=Path, default=None, help="Repository root for {sha} and provenance recording.")

    tp = sub.add_parser("table", help="Academic Markdown benchmark table from JSON.")
    tp.add_argument("data", type=Path, help="Input JSON results file.")

    args = parser.parse_args()
    data_path = args.data.resolve()
    data = json.loads(data_path.read_text(encoding="utf-8"))

    if args.kind == "table":
        print(render_academic_table(data), end="")
        return 0

    sha = _git_head_short(args.repo.resolve() if args.repo else None)
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    dark_p = out_dir / f"{args.stem}-dark.svg"
    light_p = out_dir / f"{args.stem}-light.svg"

    fn = render_pareto if args.kind == "pareto" else render_bars
    dark_p.write_text(fn(data, light=False, sha=sha), encoding="utf-8")
    light_p.write_text(fn(data, light=True, sha=sha), encoding="utf-8")
    print(f"Wrote {dark_p}")
    print(f"Wrote {light_p}")

    for p in (dark_p, light_p):
        for lvl, msg in qa_typography.check_svg_typography(p):
            print(f"[{lvl}] {msg}", file=sys.stderr)

    if args.repo:
        repo = args.repo.resolve()
        assets_dir = (repo / "assets" / "readme").resolve()
        if assets_dir in dark_p.parents or assets_dir == dark_p.parent:
            provenance.record(
                repo,
                [dark_p, light_p],
                cmd="paper_plot.py " + " ".join(shlex.quote(a) for a in sys.argv[1:]),
                inputs=[data_path],
                note=f"paper_plot {args.kind}",
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
