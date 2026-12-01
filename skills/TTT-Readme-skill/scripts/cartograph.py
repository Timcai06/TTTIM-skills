#!/usr/bin/env python3
"""Declarative TOML -> transparent dual-theme Swiss-editorial SVG diagram engine (v7 Plate Mode)."""
from __future__ import annotations

import argparse
import math
import shlex
import subprocess
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance  # noqa: E402
import qa_typography  # noqa: E402
import svgfont  # noqa: E402

MONO_STACK = "'TTTMono', ui-monospace, Menlo, monospace"
CJK_STACK = "ui-sans-serif, -apple-system, 'PingFang SC', 'Noto Sans CJK SC', 'Microsoft YaHei', sans-serif"

EDGE_WIDTHS = {1: 0.75, 2: 1.25, 3: 2.25}


@dataclass(frozen=True)
class Theme:
    mode: str  # monograph | instrument | minimal
    light: bool
    ink: str
    muted: str
    line: str
    hairline: str
    hatch: str
    accent: str
    surface_bg: str


def make_theme(mode: str, light: bool, accent_dark: str, accent_light: str) -> Theme:
    if mode == "instrument":
        if light:
            return Theme(mode, True, "#111315", "#57606a", "#8c959f", "#cfd7df", "#8c959f", accent_light, "#ffffff")
        return Theme(mode, False, "#f0f6fc", "#9da7b3", "#6e7681", "#2d333b", "#6e7681", accent_dark, "#0d1117")
    if light:
        return Theme(mode, True, "#161614", "#59636e", "#8c959f", "#d0d7de", "#8c959f", accent_light, "#ffffff")
    return Theme(mode, False, "#f3f1ec", "#9da7b3", "#6e7681", "#30363d", "#6e7681", accent_dark, "#0d1117")


def _has_cjk(s: str) -> bool:
    return any(svgfont.is_cjk_char(ch) for ch in s)


def _text_el(
    x: float,
    y: float,
    text: str,
    size: int,
    fill: str,
    weight: int = 400,
    anchor: str = "start",
    letter_spacing: float | None = None,
    data_in: str | None = None,
    uppercase: bool = False,
) -> str:
    shown = text.upper() if uppercase else text
    is_cjk = _has_cjk(shown)
    ff = CJK_STACK if is_cjk else MONO_STACK
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-family="{escape(ff)}"',
        f'font-size="{size}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
    ]
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if letter_spacing is not None:
        attrs.append(f'letter-spacing="{letter_spacing:g}"')
    if data_in is not None:
        attrs.append(f'data-in="{escape(data_in)}"')
    if not is_cjk:
        ls = letter_spacing or 0.0
        pred_w = svgfont.text_width(shown, float(size)) + max(0, len(shown) - 1) * ls
        attrs.append(f'data-w="{pred_w:.2f}"')
    return f'<text {" ".join(attrs)}>{escape(shown)}</text>'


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


def ortho_path(points: list[tuple[float, float]], r: float = 4.0) -> str:
    """Build an orthogonal SVG path with quadratic rounded corners."""
    if not points:
        return ""
    pts: list[tuple[float, float]] = [points[0]]
    for p in points[1:]:
        if abs(p[0] - pts[-1][0]) > 0.1 or abs(p[1] - pts[-1][1]) > 0.1:
            pts.append(p)
    if len(pts) < 2:
        return ""
    if len(pts) == 2:
        return f"M{pts[0][0]:.1f},{pts[0][1]:.1f} L{pts[1][0]:.1f},{pts[1][1]:.1f}"

    cmds = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(1, len(pts) - 1):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        d1 = math.hypot(bx - ax, by - ay)
        d2 = math.hypot(cx - bx, cy - by)
        rad = min(r, d1 / 2.0, d2 / 2.0)
        if rad < 0.5:
            cmds.append(f"L{bx:.1f},{by:.1f}")
            continue
        ux1, uy1 = (bx - ax) / d1, (by - ay) / d1
        ux2, uy2 = (cx - bx) / d2, (cy - by) / d2
        p_in = (bx - ux1 * rad, by - uy1 * rad)
        p_out = (bx + ux2 * rad, by + uy2 * rad)
        cmds.append(f"L{p_in[0]:.1f},{p_in[1]:.1f} Q{bx:.1f},{by:.1f} {p_out[0]:.1f},{p_out[1]:.1f}")
    cmds.append(f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}")
    return " ".join(cmds)


def _git_head_short(repo: Path) -> str:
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


def _validate_spec(spec: dict) -> None:
    layout = spec.get("layout", "strata")
    if layout not in ("strata", "bus"):
        raise ValueError(f"Unsupported layout '{layout}'; expected 'strata' or 'bus'.")

    theme_mode = spec.get("theme", "monograph")
    if theme_mode not in ("monograph", "paper", "instrument", "minimal"):
        raise ValueError(f"Unsupported theme '{theme_mode}'; expected 'monograph', 'paper', 'instrument', or 'minimal'.")

    nodes = spec.get("nodes", [])
    node_ids: set[str] = set()
    for n in nodes:
        nid = n.get("id")
        if not nid:
            raise ValueError("Every [[nodes]] entry requires an 'id'.")
        if nid in node_ids:
            raise ValueError(f"Duplicate node id '{nid}'.")
        node_ids.add(nid)

    if layout == "strata":
        layers = spec.get("layers", [])
        layer_ids = {l.get("id") for l in layers if l.get("id")}
        if not layer_ids:
            raise ValueError("Strata layout requires at least one [[layers]] entry.")
        for n in nodes:
            if n.get("layer") not in layer_ids:
                raise ValueError(f"Node '{n['id']}' references unknown layer '{n.get('layer')}'.")
    else:
        parent_map = {n["id"]: n.get("parent", "") for n in nodes}
        for nid, pid in parent_map.items():
            if pid and pid not in node_ids:
                raise ValueError(f"Node '{nid}' references unknown parent '{pid}'.")
        roots = [n["id"] for n in nodes if not n.get("parent")]
        if not roots:
            raise ValueError("Bus layout requires at least one root node without 'parent'.")
        root_id = roots[0]
        for nid in parent_map:
            depth = 0
            cur = nid
            seen = set()
            while parent_map.get(cur):
                if cur in seen:
                    raise ValueError(f"Cycle in parent links involving '{cur}'.")
                seen.add(cur)
                cur = parent_map[cur]
                depth += 1
            if cur == root_id and depth > 2:
                raise ValueError(f"Bus node '{nid}' exceeds max depth 2 under root '{root_id}'.")

    for e in spec.get("edges", []):
        u, v = e.get("from"), e.get("to")
        if u not in node_ids or v not in node_ids:
            raise ValueError(f"Edge '{u} -> {v}' references unknown node id.")

    for b in spec.get("boundaries", []):
        for m in b.get("members", []):
            if m not in node_ids:
                raise ValueError(f"Boundary '{b.get('label', '')}' references unknown member '{m}'.")

    crit = [(e["from"], e["to"]) for e in spec.get("edges", []) if e.get("critical")]
    if crit:
        adj: dict[str, set[str]] = defaultdict(set)
        crit_nodes: set[str] = set()
        for u, v in crit:
            adj[u].add(v)
            adj[v].add(u)
            crit_nodes.add(u)
            crit_nodes.add(v)
        start = crit[0][0]
        seen = {start}
        stack = [start]
        while stack:
            cur = stack.pop()
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        if seen != crit_nodes:
            raise ValueError("Critical edges span more than one disconnected chain.")


def _edge_attrs(kind: str, weight: int, stroke: str, marker_id: str) -> str:
    sw = EDGE_WIDTHS.get(int(weight), 0.75)
    parts = [
        'fill="none"',
        f'stroke="{stroke}"',
        f'stroke-width="{sw:g}"',
        'vector-effect="non-scaling-stroke"',
        f'marker-end="url(#{marker_id})"',
    ]
    if kind == "async":
        parts.append('stroke-dasharray="6 4"')
    elif kind == "write":
        parts.append('stroke-dasharray="2 3"')
        parts.append('stroke-linecap="round"')
    else:
        parts.append('stroke-linecap="round"')
        parts.append('stroke-linejoin="round"')
    return " ".join(parts)


def _draw_node_box(
    elements: list[str],
    theme: Theme,
    nid: str,
    nx: float,
    ny: float,
    nw: float,
    nh: float,
    is_ext: bool,
    is_acc: bool,
    tag: str,
    chars_acc: list[str],
) -> None:
    fill = "url(#hatch)" if is_ext else "none"
    stroke = theme.accent if is_acc else theme.line
    if theme.mode == "minimal":
        sw = 1.25 if is_acc else 1.0
        elements.append(
            f'<rect data-box="{escape(nid)}" x="{nx:.1f}" y="{ny:.1f}" width="{nw:.1f}" height="{nh:.1f}" '
            f'rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}" vector-effect="non-scaling-stroke"/>'
        )
        return

    # Plate / Instrument crisp archival box + L-brackets + left accent bar + top-right tag
    elements.append(
        f'<rect data-box="{escape(nid)}" x="{nx:.1f}" y="{ny:.1f}" width="{nw:.1f}" height="{nh:.1f}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="0.9" stroke-opacity="0.72" vector-effect="non-scaling-stroke"/>'
    )
    tick_col = theme.accent if is_acc else theme.ink
    elements.append(_l_bracket(nx, ny, 1, 1, 5, tick_col, 1.4))
    elements.append(_l_bracket(nx + nw, ny, -1, 1, 5, tick_col, 1.4))
    elements.append(_l_bracket(nx, ny + nh, 1, -1, 5, tick_col, 1.4))
    elements.append(_l_bracket(nx + nw, ny + nh, -1, -1, 5, tick_col, 1.4))
    if is_acc:
        elements.append(f'<rect x="{nx:.1f}" y="{ny:.1f}" width="3.5" height="{nh:.1f}" fill="{theme.accent}"/>')
    if tag:
        chars_acc.append(tag)
        elements.append(
            _text_el(
                nx + nw - 10.0,
                ny + 20.0,
                tag,
                size=14,
                fill=theme.accent if is_acc else theme.muted,
                anchor="end",
                data_in=nid,
            )
        )


def _render_strata(spec: dict, theme: Theme, width: int, top_y: float) -> tuple[list[str], float, set[str], list[str]]:
    pad = 24.0
    gutter = 166.0 if theme.mode == "instrument" else 132.0
    x0 = pad + gutter
    x1 = width - pad
    content_w = x1 - x0

    layers = spec.get("layers", [])
    layer_idx_map = {l["id"]: i for i, l in enumerate(layers)}
    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    boundaries = spec.get("boundaries", [])

    vols = [float(n.get("volume", 0) or 0) for n in nodes]
    vmax = max(vols) if vols and max(vols) > 0 else 0.0

    node_dims: dict[str, tuple[float, float]] = {}
    node_tags: dict[str, str] = {}
    for idx, n in enumerate(nodes, start=1):
        nid = n["id"]
        tag = "" if theme.mode == "minimal" else (f"N{idx:02d}" if theme.mode == "instrument" else f"{idx:02d}")
        node_tags[nid] = tag
        label = str(n.get("label", nid))
        note = str(n.get("note", "") or "")
        tag_pad = (svgfont.text_width(tag, 14.0) + 18.0) if tag else 0.0
        lbl_w = svgfont.text_width(label, 17.0) + tag_pad + 28.0
        note_w = (svgfont.text_width(note, 14.0) + 28.0) if note else 0.0
        tw = max(lbl_w, note_w)
        v = float(n.get("volume", 0) or 0)
        if vmax > 0 and v > 0:
            tw = max(tw, 96.0 + 120.0 * math.sqrt(v / vmax))
        tw = min(tw, content_w)
        h = 54.0 if note else 32.0
        node_dims[nid] = (tw, h)

    nodes_by_layer: dict[str, list[dict]] = {l["id"]: [] for l in layers}
    for n in nodes:
        nodes_by_layer[n["layer"]].append(n)

    preds: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        preds[e["to"]].append(e["from"])

    pos_in_prev: dict[str, float] = {}
    for l_i, l in enumerate(layers):
        lid = l["id"]
        cur_list = nodes_by_layer[lid]
        if l_i > 0:
            indexed = list(enumerate(cur_list))

            def _key(item: tuple[int, dict]) -> tuple[float, int]:
                orig_idx, node = item
                p_vals = [pos_in_prev[p] for p in preds.get(node["id"], []) if p in pos_in_prev]
                bary = sum(p_vals) / len(p_vals) if p_vals else float(orig_idx)
                return (bary, orig_idx)

            indexed.sort(key=_key)
            cur_list = [item[1] for item in indexed]
            nodes_by_layer[lid] = cur_list
        for idx, node in enumerate(cur_list):
            pos_in_prev[node["id"]] = float(idx)

    layers_with_boundary: set[str] = set()
    node_layer_lookup = {n["id"]: n["layer"] for n in nodes}
    for b in boundaries:
        for m in b.get("members", []):
            if m in node_layer_lookup:
                layers_with_boundary.add(node_layer_lookup[m])

    node_boxes: dict[str, tuple[float, float, float, float]] = {}
    layer_bands: list[tuple[dict, float, float, float]] = []
    cur_y = top_y
    gap = 20.0
    row_gap = 16.0
    band_pad = 20.0

    for l in layers:
        lid = l["id"]
        lnodes = nodes_by_layer[lid]
        band_top = cur_y
        top_pad = 36.0 if lid in layers_with_boundary else band_pad
        y = band_top + top_pad
        row_x = x0
        row_h = 0.0
        for n in lnodes:
            nid = n["id"]
            nw, nh = node_dims[nid]
            if row_x > x0 and (row_x + nw) > x1 + 0.5:
                y += row_h + row_gap
                row_x = x0
                row_h = 0.0
            node_boxes[nid] = (row_x, y, nw, nh)
            row_x += nw + gap
            row_h = max(row_h, nh)
        band_bottom = (y + row_h + band_pad) if lnodes else (band_top + band_pad * 2)
        layer_bands.append((l, band_top, band_bottom, top_pad))
        cur_y = band_bottom

    elements: list[str] = []
    chars_acc: list[str] = []

    if theme.mode != "minimal":
        elements.append(f'<rect x="{pad:.1f}" y="{top_y:.1f}" width="{x1 - pad:.1f}" height="{cur_y - top_y:.1f}" fill="url(#gridpat)"/>')

    for i, (l, btop, _bbot, top_pad) in enumerate(layer_bands, start=1):
        raw_lbl = str(l.get("label", l["id"])).upper()
        lbl = f"[L{i}] {raw_lbl}" if theme.mode == "instrument" else raw_lbl
        chars_acc.append(lbl)
        elements.append(
            f'<line x1="{pad:.1f}" y1="{btop:.1f}" x2="{x1:.1f}" y2="{btop:.1f}" '
            f'stroke="{theme.hairline}" stroke-width="1" vector-effect="non-scaling-stroke"/>'
        )
        elements.append(_text_el(pad, btop + top_pad + 15.0, lbl, size=14, fill=theme.muted, letter_spacing=0.9))

    elements.append(
        f'<line x1="{pad:.1f}" y1="{cur_y:.1f}" x2="{x1:.1f}" y2="{cur_y:.1f}" '
        f'stroke="{theme.hairline}" stroke-width="1" vector-effect="non-scaling-stroke"/>'
    )

    used_features: set[str] = set()

    for b in boundaries:
        members = b.get("members", [])
        if not members:
            continue
        used_features.add("boundary")
        bx0 = min(node_boxes[m][0] for m in members) - 10.0
        by0 = min(node_boxes[m][1] for m in members) - 10.0
        bx1 = max(node_boxes[m][0] + node_boxes[m][2] for m in members) + 10.0
        by1 = max(node_boxes[m][1] + node_boxes[m][3] for m in members) + 10.0
        elements.append(
            f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bx1 - bx0:.1f}" height="{by1 - by0:.1f}" '
            f'fill="none" stroke="{theme.muted}" stroke-width="1" stroke-dasharray="8 3 2 3" '
            f'vector-effect="non-scaling-stroke"/>'
        )
        blbl = str(b.get("label", ""))
        if blbl:
            chars_acc.append(blbl)
            elements.append(_text_el(bx0, by0 - 6.0, blbl, size=14, fill=theme.muted))

    node_map = {n["id"]: n for n in nodes}
    for n in nodes:
        nid = n["id"]
        nx, ny, nw, nh = node_boxes[nid]
        is_ext = bool(n.get("external"))
        is_acc = bool(n.get("accent"))
        if is_ext:
            used_features.add("external")
        _draw_node_box(elements, theme, nid, nx, ny, nw, nh, is_ext, is_acc, node_tags[nid], chars_acc)
        lbl = str(n.get("label", nid))
        note = str(n.get("note", "") or "")
        chars_acc.append(lbl)
        elements.append(_text_el(nx + 14.0, ny + 21.0, lbl, size=17, fill=theme.ink, weight=500, data_in=nid))
        if note:
            chars_acc.append(note)
            elements.append(_text_el(nx + 14.0, ny + 42.0, note, size=14, fill=theme.muted, weight=400, data_in=nid))

    in_edges: dict[str, list[int]] = defaultdict(list)
    out_edges: dict[str, list[int]] = defaultdict(list)
    for idx, e in enumerate(edges):
        out_edges[e["from"]].append(idx)
        in_edges[e["to"]].append(idx)

    bend_r = 2.0 if theme.mode == "instrument" else (0.0 if theme.mode == "monograph" else 4.0)
    for idx, e in enumerate(edges):
        u, v = e["from"], e["to"]
        kind = e.get("kind", "sync")
        weight = int(e.get("weight", 1))
        critical = bool(e.get("critical", False))
        used_features.add(kind)

        lu = layer_idx_map[node_map[u]["layer"]]
        lv = layer_idx_map[node_map[v]["layer"]]
        ux, uy, uw, uh = node_boxes[u]
        vx, vy, vw, vh = node_boxes[v]

        if abs(lv - lu) > 1:
            print(
                f"WARN: edge '{u} -> {v}' spans {abs(lv - lu)} layers; consider 'bus' layout or intermediate layer.",
                file=sys.stderr,
            )

        if lu == lv:
            if ux + uw <= vx:
                pts = [(ux + uw, uy + uh / 2.0), (vx, vy + vh / 2.0)]
            elif vx + vw <= ux:
                pts = [(ux, uy + uh / 2.0), (vx + vw, vy + vh / 2.0)]
            else:
                pts = [(ux + uw / 2.0, uy + uh), (ux + uw / 2.0, (uy + uh + vy) / 2.0), (vx + vw / 2.0, (uy + uh + vy) / 2.0), (vx + vw / 2.0, vy)]
        else:
            oi = out_edges[u].index(idx)
            ii = in_edges[v].index(idx)
            ox = (oi - (len(out_edges[u]) - 1) / 2.0) * 8.0
            ix = (ii - (len(in_edges[v]) - 1) / 2.0) * 8.0
            ox = max(-uw * 0.35, min(uw * 0.35, ox))
            ix = max(-vw * 0.35, min(vw * 0.35, ix))
            if lv > lu:
                xs, ys = ux + uw / 2.0 + ox, uy + uh
                xt, yt = vx + vw / 2.0 + ix, vy
                ym = ys + 10.0 if node_map[v]["layer"] in layers_with_boundary else (ys + yt) / 2.0
            else:
                xs, ys = ux + uw / 2.0 + ox, uy
                xt, yt = vx + vw / 2.0 + ix, vy + vh
                ym = (ys + yt) / 2.0
            pts = [(xs, ys), (xs, ym), (xt, ym), (xt, yt)]

        d = ortho_path(pts, r=bend_r)
        stroke = theme.accent if critical else theme.line
        marker = "arr-acc" if critical else "arr-line"
        elements.append(f'<path d="{d}" {_edge_attrs(kind, weight, stroke, marker)}/>')
        if theme.mode in ("monograph", "paper"):
            elements.append(f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="2.5" fill="{stroke}"/>')
        elif theme.mode == "instrument":
            elements.append(f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="2.5" fill="{theme.surface_bg}" stroke="{stroke}" stroke-width="1.2"/>')
        if critical:
            elements.append(
                f'<path d="{d}" class="pulse" pathLength="200" fill="none" stroke="{theme.accent}" '
                f'stroke-width="{EDGE_WIDTHS.get(weight, 0.75) + 0.5:g}" stroke-dasharray="10 190" '
                f'stroke-linecap="round" opacity="0.8" vector-effect="non-scaling-stroke"/>'
            )
        elbl = str(e.get("label", "") or "").strip()
        if elbl:
            chars_acc.append(elbl)
            if len(pts) == 2:
                mx, my = (pts[0][0] + pts[1][0]) / 2.0, pts[0][1] - 6.0
                elements.append(_text_el(mx, my, elbl, size=14, fill=theme.accent if critical else theme.muted, anchor="middle"))
            else:
                mx = (pts[1][0] + pts[2][0]) / 2.0
                my = pts[1][1] - 6.0
                if abs(pts[1][0] - pts[2][0]) < 56.0:
                    ymid = (pts[0][1] + pts[-1][1]) / 2.0 + 4.0
                    if pts[2][0] < pts[1][0]:
                        elements.append(_text_el(min(pts[1][0], pts[2][0]) - 8.0, ymid, elbl, size=14, fill=theme.accent if critical else theme.muted, anchor="end"))
                    else:
                        elements.append(_text_el(max(pts[1][0], pts[2][0]) + 8.0, ymid, elbl, size=14, fill=theme.accent if critical else theme.muted, anchor="start"))
                else:
                    elements.append(_text_el(mx, my, elbl, size=14, fill=theme.accent if critical else theme.muted, anchor="middle"))

    return (elements, cur_y, used_features, chars_acc)


def _render_bus(spec: dict, theme: Theme, width: int, top_y: float) -> tuple[list[str], float, set[str], list[str]]:
    pad = 24.0
    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    edge_by_pair = {(e["from"], e["to"]): e for e in edges}

    roots = [n for n in nodes if not n.get("parent")]
    root = roots[0]
    root_id = root["id"]

    children_of: dict[str, list[dict]] = defaultdict(list)
    for n in nodes:
        if n["id"] == root_id:
            continue
        pid = n.get("parent") or root_id
        children_of[pid].append(n)

    elements: list[str] = []
    chars_acc: list[str] = []
    used_features: set[str] = set()

    h = 32.0
    pitch = h + 14.0
    cur_y = top_y
    tag_counter = 0

    def _draw_node(n: dict, nx: float, ny: float) -> tuple[float, float, float, float]:
        nonlocal tag_counter
        tag_counter += 1
        nid = n["id"]
        lbl = str(n.get("label", nid))
        note = str(n.get("note", "") or "")
        tag = "" if theme.mode == "minimal" else (f"N{tag_counter:02d}" if theme.mode == "instrument" else f"{tag_counter:02d}")
        chars_acc.append(lbl)
        tag_pad = (svgfont.text_width(tag, 14.0) + 18.0) if tag else 0.0
        nw = svgfont.text_width(lbl, 17.0) + tag_pad + 28.0
        is_ext = bool(n.get("external"))
        is_acc = bool(n.get("accent"))
        if is_ext:
            used_features.add("external")
        _draw_node_box(elements, theme, nid, nx, ny, nw, h, is_ext, is_acc, tag, chars_acc)
        elements.append(_text_el(nx + 14.0, ny + 21.0, lbl, size=17, fill=theme.ink, weight=500, data_in=nid))
        if note:
            chars_acc.append(note)
            elements.append(_text_el(nx + nw + 16.0, ny + 21.0, note, size=14, fill=theme.muted, weight=400))
        return (nx, ny, nw, h)

    _draw_node(root, pad, cur_y)
    trunk_x = pad + 12.0
    trunk_top = cur_y + h
    cur_y += pitch

    last_group = ""
    lvl1_x = pad + 44.0
    lvl2_x = lvl1_x + 32.0
    sub_trunk_x = lvl1_x + 12.0

    for child in children_of[root_id]:
        grp = str(child.get("group", "") or "")
        if grp and grp != last_group:
            last_group = grp
            chars_acc.append(grp.upper())
            elements.append(_text_el(lvl1_x, cur_y + 18.0, grp, size=14, fill=theme.muted, letter_spacing=1.2, uppercase=True))
            cur_y += 26.0

        cx, cy, _cw, ch = _draw_node(child, lvl1_x, cur_y)
        edge = edge_by_pair.get((root_id, child["id"]), {})
        kind = edge.get("kind", "sync")
        weight = int(edge.get("weight", 1))
        critical = bool(edge.get("critical", False) or child.get("critical", False))
        used_features.add(kind)

        d = ortho_path([(trunk_x, trunk_top), (trunk_x, cy + ch / 2.0), (cx, cy + ch / 2.0)], r=4.0)
        stroke = theme.accent if critical else theme.line
        marker = "arr-acc" if critical else "arr-line"
        elements.append(f'<path d="{d}" {_edge_attrs(kind, weight, stroke, marker)}/>')
        if critical:
            elements.append(
                f'<path d="{d}" class="pulse" pathLength="200" fill="none" stroke="{theme.accent}" '
                f'stroke-width="{EDGE_WIDTHS.get(weight, 0.75) + 0.5:g}" stroke-dasharray="10 190" '
                f'stroke-linecap="round" opacity="0.8" vector-effect="non-scaling-stroke"/>'
            )
        cur_y += pitch

        sub_top = cy + ch
        for gchild in children_of.get(child["id"], []):
            gx, gy, _gw, gh = _draw_node(gchild, lvl2_x, cur_y)
            gedge = edge_by_pair.get((child["id"], gchild["id"]), {})
            gkind = gedge.get("kind", "sync")
            gweight = int(gedge.get("weight", 1))
            gcrit = bool(gedge.get("critical", False) or gchild.get("critical", False))
            used_features.add(gkind)
            gd = ortho_path([(sub_trunk_x, sub_top), (sub_trunk_x, gy + gh / 2.0), (gx, gy + gh / 2.0)], r=4.0)
            gstroke = theme.accent if gcrit else theme.line
            gmarker = "arr-acc" if gcrit else "arr-line"
            elements.append(f'<path d="{gd}" {_edge_attrs(gkind, gweight, gstroke, gmarker)}/>')
            if gcrit:
                elements.append(
                    f'<path d="{gd}" class="pulse" pathLength="200" fill="none" stroke="{theme.accent}" '
                    f'stroke-width="{EDGE_WIDTHS.get(gweight, 0.75) + 0.5:g}" stroke-dasharray="10 190" '
                    f'stroke-linecap="round" opacity="0.8" vector-effect="non-scaling-stroke"/>'
                )
            cur_y += pitch

    return (elements, cur_y - 6.0, used_features, chars_acc)


def render_diagram(spec: dict, theme: Theme) -> str:
    default_w = 800 if theme.mode == "instrument" else 760
    width = int(spec.get("width", default_w))
    pad = 24.0
    layout = spec.get("layout", "strata")

    header_els: list[str] = []
    chars_acc: list[str] = []
    top_y = pad

    if theme.mode != "minimal":
        top_y = 52.0 if theme.mode == "paper" else 48.0
        default_plate = (
            "FIG. 2 — METHOD ARCHITECTURE"
            if theme.mode == "paper"
            else ("PLATE II — SYSTEM TOPOLOGY" if theme.mode == "monograph" else "[SYS.02] SYSTEM TOPOLOGY")
        )
        plate_l = str(spec.get("plate") or default_plate)
        plate_r = str(spec.get("rev") or "")
        chars_acc.extend([plate_l, plate_r])
        if theme.mode == "paper":
            header_els.append(_crosshair(10, 10, 5, theme.line))
            header_els.append(_crosshair(width - 10, 10, 5, theme.line))
            header_els.append(f'<line x1="{pad:.1f}" y1="16" x2="{width - pad:.1f}" y2="16" stroke="{theme.ink}" stroke-opacity="0.78" stroke-width="1.6"/>')
            header_els.append(f'<line x1="{pad:.1f}" y1="20" x2="{width - pad:.1f}" y2="20" stroke="{theme.hairline}" stroke-width="0.8"/>')
            header_els.append(_text_el(pad, 39.0, plate_l, size=14, fill=theme.ink, letter_spacing=0.8))
            if plate_r:
                header_els.append(_text_el(width - pad, 39.0, plate_r, size=14, fill=theme.muted, anchor="end"))
        elif theme.mode == "monograph":
            header_els.append(_crosshair(10, 10, 5, theme.line))
            header_els.append(_crosshair(width - 10, 10, 5, theme.line))
            header_els.append(_text_el(pad, 30.0, plate_l, size=14, fill=theme.ink, letter_spacing=0.8))
            if plate_r:
                header_els.append(_text_el(width - pad, 30.0, plate_r, size=14, fill=theme.muted, anchor="end"))
        else:
            header_els.append(_l_bracket(8, 8, 1, 1, 10, theme.line, 1.3))
            header_els.append(_l_bracket(width - 8, 8, -1, 1, 10, theme.line, 1.3))
            header_els.append(f'<circle cx="{pad + 4:.1f}" cy="25.0" r="3.5" fill="{theme.accent}"/>')
            header_els.append(_text_el(pad + 15.0, 30.0, plate_l, size=14, fill=theme.ink))
            if plate_r:
                header_els.append(_text_el(width - pad, 30.0, plate_r, size=14, fill=theme.muted, anchor="end"))

    if layout == "strata":
        elements, bottom_y, used_features, body_chars = _render_strata(spec, theme, width, top_y)
    else:
        elements, bottom_y, used_features, body_chars = _render_bus(spec, theme, width, top_y)
    chars_acc.extend(body_chars)
    elements = header_els + elements

    legend_y = bottom_y + 24.0
    legend_items: list[tuple[str, str]] = []
    for key, label in [
        ("sync", "sync"),
        ("async", "async"),
        ("write", "write"),
        ("external", "external"),
        ("boundary", "boundary"),
    ]:
        if key in used_features:
            legend_items.append((key, label))

    source_txt = str(spec.get("source", "")).strip()
    source_full = f"source · {source_txt}" if source_txt else ""
    chars_acc.append(source_full)
    for _, lbl in legend_items:
        chars_acc.append(lbl)

    lx = pad
    legend_svg: list[str] = []
    for key, label in legend_items:
        sample_y = legend_y - 4.0
        if key in ("sync", "async", "write"):
            dash = ' stroke-dasharray="6 4"' if key == "async" else (' stroke-dasharray="2 3" stroke-linecap="round"' if key == "write" else "")
            legend_svg.append(
                f'<line x1="{lx:.1f}" y1="{sample_y:.1f}" x2="{lx + 22.0:.1f}" y2="{sample_y:.1f}" '
                f'stroke="{theme.line}" stroke-width="1.25"{dash} vector-effect="non-scaling-stroke"/>'
            )
        elif key == "external":
            legend_svg.append(
                f'<rect x="{lx:.1f}" y="{sample_y - 6.0:.1f}" width="18" height="12" '
                f'fill="url(#hatch)" stroke="{theme.line}" stroke-width="1" vector-effect="non-scaling-stroke"/>'
            )
        elif key == "boundary":
            legend_svg.append(
                f'<rect x="{lx:.1f}" y="{sample_y - 6.0:.1f}" width="18" height="12" '
                f'fill="none" stroke="{theme.muted}" stroke-width="1" stroke-dasharray="5 2 2 2" vector-effect="non-scaling-stroke"/>'
            )
        sample_w = 28.0 if key in ("sync", "async", "write") else 24.0
        legend_svg.append(_text_el(lx + sample_w, legend_y, label, size=14, fill=theme.muted))
        lx += sample_w + svgfont.text_width(label, 14.0) + 18.0

    source_w = svgfont.text_width(source_full, 14.0) if source_full else 0.0
    if source_full:
        if lx + source_w <= width - pad:
            legend_svg.append(_text_el(width - pad, legend_y, source_full, size=14, fill=theme.muted, anchor="end"))
            final_bottom = legend_y + 6.0
        else:
            legend_svg.append(_text_el(pad, legend_y + 22.0, source_full, size=14, fill=theme.muted))
            final_bottom = legend_y + 28.0
    else:
        final_bottom = legend_y + 6.0

    elements.extend(legend_svg)
    height = int(math.ceil(final_bottom + pad))

    if theme.mode in ("monograph", "paper"):
        elements.append(_crosshair(10, height - 10, 5, theme.line))
        elements.append(_crosshair(width - 10, height - 10, 5, theme.line))
    elif theme.mode == "instrument":
        elements.append(_l_bracket(8, height - 8, 1, -1, 10, theme.line, 1.3))
        elements.append(_l_bracket(width - 8, height - 8, -1, -1, 10, theme.line, 1.3))

    font_css = svgfont.embed_css("".join(chars_acc))
    has_pulse = any(e.get("critical") for e in spec.get("edges", [])) or any(n.get("critical") for n in spec.get("nodes", []))
    pulse_css = (
        "@keyframes run{to{stroke-dashoffset:-200}}"
        ".pulse{animation:run 5s linear infinite}"
        "@media (prefers-reduced-motion: reduce){.pulse{animation:none;opacity:0}}"
        if has_pulse
        else ""
    )

    if theme.mode in ("monograph", "paper"):
        grid_pat = f'<pattern id="gridpat" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="0.85" fill="{theme.line}" opacity="0.22"/></pattern>'
    else:
        grid_pat = (
            f'<pattern id="gridpat" width="36" height="36" patternUnits="userSpaceOnUse">'
            f'<path d="M16,18 H20 M18,16 V20" stroke="{theme.line}" stroke-width="0.7" opacity="0.22"/></pattern>'
        )

    title = str(spec.get("title", "Architecture diagram"))
    desc = str(spec.get("desc", ""))
    body = "\n  ".join(elements)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">\n'
        f"  <title>{escape(title)}</title>\n"
        f"  <desc>{escape(desc)}</desc>\n"
        f"  <style>{font_css}{pulse_css}</style>\n"
        f"  <defs>\n"
        f'    <marker id="arr-line" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">\n'
        f'      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{theme.line}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">\n'
        f'      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{theme.accent}"/>\n'
        f"    </marker>\n"
        f'    <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">\n'
        f'      <line x1="0" y1="0" x2="0" y2="6" stroke="{theme.hatch}" stroke-opacity="0.45" stroke-width="1"/>\n'
        f"    </pattern>\n"
        f"    {grid_pat}\n"
        f"  </defs>\n"
        f"  {body}\n"
        f"</svg>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a declarative TOML spec to dual-theme Swiss SVG diagrams.")
    parser.add_argument("spec", type=Path, help="Input TOML diagram spec.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    parser.add_argument("--stem", default="arch", help="Output filename stem (default: arch).")
    parser.add_argument("--repo", type=Path, default=None, help="Repository root for {sha} substitution and provenance.")
    args = parser.parse_args()

    spec_path = args.spec.resolve()
    spec = tomllib.loads(spec_path.read_text(encoding="utf-8"))
    try:
        _validate_spec(spec)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.repo:
        sha = _git_head_short(args.repo.resolve())
        for key in ("source", "rev"):
            if "{sha}" in str(spec.get(key, "")):
                spec[key] = str(spec[key]).replace("{sha}", sha)

    theme_mode = str(spec.get("theme", "monograph")).lower()
    default_acc_d = "#ff6b2b" if theme_mode == "instrument" else ("#8fe3c0" if theme_mode == "paper" else "#e0a96d")
    default_acc_l = "#d9480f" if theme_mode == "instrument" else ("#1d6a4f" if theme_mode == "paper" else "#9a6700")
    acc_dark = str(spec.get("accent_dark", default_acc_d))
    acc_light = str(spec.get("accent_light", default_acc_l))

    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    dark_path = out_dir / f"{args.stem}-dark.svg"
    light_path = out_dir / f"{args.stem}-light.svg"

    dark_path.write_text(render_diagram(spec, make_theme(theme_mode, False, acc_dark, acc_light)), encoding="utf-8")
    light_path.write_text(render_diagram(spec, make_theme(theme_mode, True, acc_dark, acc_light)), encoding="utf-8")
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
                cmd="cartograph.py " + " ".join(shlex.quote(a) for a in sys.argv[1:]),
                inputs=[spec_path],
                note=f"cartograph {spec.get('layout', 'strata')} ({theme_mode})",
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
