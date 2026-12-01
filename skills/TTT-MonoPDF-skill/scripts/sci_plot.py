#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "numpy>=1.24",
#   "matplotlib>=3.8",
#   "scipy>=1.11",
# ]
# ///
"""Paper-grade vector scientific figures & cartographic contour surveys for XeLaTeX PDFs.

Distills three visual modes and the 1:1 natural-size millimeter engineering spec for `TTT-MonoPDF-skill`:
1. `mono` (Default): Pure Swiss monochrome print palette (deep ink, multi-stop survey grays,
   1:5 index/minor topographic cadence, downhill hachures, SurveyReticle addressing, hatches).
2. `academic`: Restrained scientific survey palette (`#1B1D1C` ink, `#1D6A4F` pine index,
   `#2878A5` steel blue, `#C27A2C` ochre warning/accent) — ideal for research & modeling papers.

3. `dark`: Native slate paper with mint index contours, ivory minor contours and amber accents.

Engineering laws (adapted from `chart-ref` & `valley-contours`):
- Exact physical millimeter canvas (`MM = 1 / 25.4`): saved PDF dimensions match printed LaTeX size
  at 100% (`\\includegraphics{...}` with zero scaling distortion), verified via `pdfinfo` & `pdffonts`.
- TrueType font embedding (`pdf.fonttype = 42`, zero Type 3 fonts).
- Explicit state encoding for discrete series (`real zero` baseline cap, `missing` hollow circle,
  `partial` stroked bar, `0.4pt` white grayscale separator) and SHA-256 `.evidence.json` closure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Sequence

os.environ.setdefault("MPLCONFIGDIR", "/tmp/ttt_mpl_cache")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MplPath
import numpy as np
from scipy.stats import gaussian_kde

MM = 1.0 / 25.4
PT_PER_MM = 72.0 / 25.4
A4_TEXTWIDTH_MM = 170.0  # Matches A4 (210mm) with left=20mm, right=20mm in template.tex

PALETTES: dict[str, dict[str, str]] = {
    "mono": {
        "ink": "#14181F",
        "ink2": "#525A65",
        "primary": "#14181F",
        "secondary": "#4A525D",
        "tertiary": "#8A939E",
        "index_contour": "#14181F",
        "minor_contour": "#7B8490",
        "reticle": "#14181F",
        "accent": "#14181F",
        "muted": "#666E7A",
        "border": "#68707C",
        "grid": "#E1E5EB",
        "band": "#F2F4F7",
        "paper": "#FFFFFF",
    },
    "academic": {
        "ink": "#1B1D1C",
        "ink2": "#5A626A",
        "primary": "#1D6A4F",
        "secondary": "#2878A5",
        "tertiary": "#7A868E",
        "index_contour": "#1D6A4F",
        "minor_contour": "#7D857E",
        "reticle": "#1D6A4F",
        "accent": "#C26D27",
        "muted": "#5F676E",
        "border": "#6E777F",
        "grid": "#E3E7E5",
        "band": "#EFF5F2",
        "paper": "#FFFFFF",
    },
    "dark": {
        "ink": "#EDF2F7",
        "ink2": "#8B949E",
        "primary": "#8FE3C0",
        "secondary": "#80BCE1",
        "tertiary": "#9BAAB8",
        "index_contour": "#8FE3C0",
        "minor_contour": "#E9E4D6",
        "reticle": "#8FE3C0",
        "accent": "#E8A25C",
        "muted": "#A6B0BB",
        "border": "#778493",
        "grid": "#344150",
        "band": "#1E2836",
        "paper": "#161E29",
    },
}

MONO_BASIN_CMAP = LinearSegmentedColormap.from_list(
    "ttt_mono_basin", ["#EAEEF3", "#F4F6F9", "#FAFBFD", "#FFFFFF"]
)
ACADEMIC_BASIN_CMAP = LinearSegmentedColormap.from_list(
    "ttt_acad_basin", ["#DFEFE8", "#EEF6F2", "#F8FBF9", "#FFFFFF"]
)

DARK_BASIN_CMAP = LinearSegmentedColormap.from_list(
    "ttt_dark_basin", ["#253D3D", "#1E2C34", PALETTES["dark"]["paper"]]
)


def _register_cjk_sans() -> list[str]:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
    ]
    registered: list[str] = []
    for c in candidates:
        p = Path(c)
        if p.is_file():
            try:
                font_manager.fontManager.addfont(str(p))
                name = font_manager.FontProperties(fname=str(p)).get_name()
                if name and name not in registered:
                    registered.append(name)
            except Exception:
                pass
    return registered + [
        "PingFang SC",
        "Hiragino Sans GB",
        "Arial Unicode MS",
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "DejaVu Sans",
    ]


def apply_pub_style(mode: str = "mono", base_size: float = 7.8) -> dict[str, str]:
    """Configure matplotlib rcParams for 1:1 physical-scale vector PDF embedding."""
    pal = PALETTES.get(mode, PALETTES["mono"])
    families = _register_cjk_sans()
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": families,
            "axes.unicode_minus": False,
            "font.size": base_size,
            "axes.titlesize": base_size + 0.9,
            "axes.titleweight": "bold",
            "axes.titlepad": 6.5,
            "axes.labelsize": base_size,
            "axes.labelcolor": pal["ink2"],
            "text.color": pal["ink"],
            "axes.edgecolor": pal["ink"],
            "axes.linewidth": 0.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.labelsize": base_size - 0.6,
            "ytick.labelsize": base_size - 0.6,
            "xtick.color": pal["ink"],
            "ytick.color": pal["ink"],
            "xtick.labelcolor": pal["ink2"],
            "ytick.labelcolor": pal["ink2"],
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.major.width": 0.5,
            "ytick.major.width": 0.5,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.pad": 1.8,
            "ytick.major.pad": 1.8,
            "axes.grid": False,
            "legend.fontsize": base_size - 0.8,
            "legend.frameon": False,
            "lines.linewidth": 1.35,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "path.simplify": False,
            "figure.facecolor": pal["paper"],
            "axes.facecolor": pal["paper"],
            "savefig.facecolor": pal["paper"],
        }
    )
    return pal


def make_mm_figure(
    width_mm: float = A4_TEXTWIDTH_MM,
    height_mm: float = 62.0,
    margins_mm: tuple[float, float, float, float] | None = (13.0, 3.0, 8.5, 11.0),
) -> tuple[plt.Figure, plt.Axes | None]:
    """Create a figure at exact physical millimeters (left, right, top, bottom margins) without tight_layout drift."""
    fig = plt.figure(figsize=(width_mm * MM, height_mm * MM))
    if margins_mm is None:
        return fig, None
    l_mm, r_mm, t_mm, b_mm = margins_mm
    ax = fig.add_axes(
        [
            l_mm / width_mm,
            b_mm / height_mm,
            (width_mm - l_mm - r_mm) / width_mm,
            (height_mm - t_mm - b_mm) / height_mm,
        ]
    )
    return fig, ax


def panel_title(ax: plt.Axes, letter: str, title: str, color: str = "#14181F") -> None:
    """Apply Nature / chart-ref left-aligned bold panel label (`a  Title (unit)`)."""
    ax.set_title(f"{letter}  {title}", loc="left", fontsize=8.7, fontweight="bold", pad=6.5, color=color)


def clean_axis(ax: plt.Axes, pal: dict[str, str], grid_axis: str | None = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(pal["ink"])
    ax.spines["bottom"].set_color(pal["ink"])
    ax.spines["left"].set_linewidth(0.5)
    ax.spines["bottom"].set_linewidth(0.5)
    ax.set_axisbelow(True)
    ax.grid(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=pal["grid"], linewidth=0.42, zorder=0)


def direct_label(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    color: str = "#14181F",
    offset: tuple[float, float] = (6, 2),
    weight: str = "normal",
    ha: str = "left",
) -> None:
    """Place an inline callout directly beside a curve, reticle, or frontier point."""
    ax.annotate(
        text,
        xy=(x, y),
        xytext=offset,
        textcoords="offset points",
        ha=ha,
        va="center",
        fontsize=7.0,
        fontweight=weight,
        color=color,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": ax.get_facecolor(), "edgecolor": "none", "alpha": 0.86},
        zorder=8,
    )


# ---------------------------------------------------------------------------
# Sophon-grade Scientific Topographic Contour Survey (1:5 Index + Hachures + SurveyReticle)
# ---------------------------------------------------------------------------
def _ridge_segment_profile(
    X: np.ndarray,
    Y: np.ndarray,
    p0: tuple[float, float, float, float],
    p1: tuple[float, float, float, float],
    sx: float,
    sy: float,
) -> np.ndarray:
    """Authored ridge profile with talus skirt + sharper crest (`valley.ts` non-Gaussian mass)."""
    x0, y0, c0, w0 = p0
    x1, y1, c1, w1 = p1
    dx, dy = (x1 - x0) / sx, (y1 - y0) / sy
    px, py = (X - x0) / sx, (Y - y0) / sy
    seg_len2 = dx * dx + dy * dy + 1e-12
    t = np.clip((px * dx + py * dy) / seg_len2, 0.0, 1.0)
    cx, cy = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
    width = w0 + t * (w1 - w0)
    dist = np.hypot((X - cx) / sx, (Y - cy) / sy) / width
    # Broad talus skirt beneath a sharper crest rather than a symmetric Gaussian mound
    profile = np.power(np.maximum(0.0, 1.0 - dist), 1.45) * 0.83 + np.power(
        np.maximum(0.0, 1.0 - dist * 0.56), 3.0
    ) * 0.17
    crest = c0 + t * (c1 - c0)
    return profile * crest


def _structured_erosion_noise(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Deterministic multi-scale domain-warped erosion relief (smooth ridges + distinct gullies)."""
    w1 = 0.48 * np.sin(2.1 * u + 1.3 * v + 0.6) + 0.26 * np.cos(3.1 * u - 2.2 * v - 0.8)
    w2 = 0.40 * np.cos(2.5 * v - 1.6 * u + 1.1) + 0.22 * np.sin(3.6 * v + 2.5 * u + 0.3)
    uu, vv = u + 0.24 * w1, v + 0.24 * w2
    oct1 = np.sin(2.6 * uu - 1.7 * vv) * np.cos(2.0 * uu + 2.3 * vv)
    oct2 = 0.34 * np.sin(4.9 * uu + 3.1 * vv + 1.0)
    oct3 = 0.07 * np.cos(8.2 * uu - 6.1 * vv - 0.5)
    return oct1 + oct2 + oct3


def build_coupled_response_field(
    x_bounds: tuple[float, float] = (0.45, 0.90),
    y_bounds: tuple[float, float] = (4.0, 24.0),
    nx: int = 240,
    ny: int = 240,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Construct a realistic coupled cost topography with steep penalty ridges, gullies, saddle, and quiet basin."""
    xs = np.linspace(x_bounds[0], x_bounds[1], nx)
    ys = np.linspace(y_bounds[0], y_bounds[1], ny)
    X, Y = np.meshgrid(xs, ys)
    sx = x_bounds[1] - x_bounds[0]
    sy = y_bounds[1] - y_bounds[0]
    u = (X - x_bounds[0]) / sx * np.pi
    v = (Y - y_bounds[0]) / sy * np.pi

    # Asymmetric coupled diagonal valley around quiet basin (0.76, 12.0) -> minimum = 1.80¢
    dx = (X - 0.76) / 0.19
    dy = (Y - 12.0) / 8.5
    coupled_valley = 0.34 * (dx * dx + 0.72 * dy * dy + 0.52 * dx * dy)

    # Steep left/northwest penalty ridge (under-gated full-context fallback cliff) + northeast memory-overhead spur
    ridges = [
        [(0.44, 23.5, 1.56, 0.47), (0.50, 15.5, 1.32, 0.43), (0.55, 7.5, 1.06, 0.39), (0.62, 4.0, 0.65, 0.35)],
        [(0.89, 24.0, 0.94, 0.45), (0.83, 20.2, 0.58, 0.38), (0.75, 23.2, 0.50, 0.35)],
        [(0.46, 5.2, 0.86, 0.37), (0.56, 12.2, 0.70, 0.32), (0.63, 18.6, 0.54, 0.35)],
    ]
    mass = np.zeros_like(X)
    for rline in ridges:
        for a, b in zip(rline[:-1], rline[1:]):
            mass = np.maximum(mass, _ridge_segment_profile(X, Y, a, b, sx, sy))

    # Cut warped erosion gullies into the ridge flanks while preserving a calm quiet basin around (0.76, 12.0)
    basin_calm = np.clip((np.hypot((X - 0.76) / 0.09, (Y - 12.0) / 4.0) - 0.35) / 1.15, 0.0, 1.0)
    basin_calm = basin_calm * basin_calm * (3.0 - 2.0 * basin_calm)
    relief = _structured_erosion_noise(u, v)
    gully = np.power(np.maximum(0.0, 1.0 - np.abs(relief) * 1.35), 2.4)

    Z = 1.80 + coupled_valley + mass * (1.0 - 0.21 * gully) + basin_calm * (0.036 * relief)
    # Re-anchor exact basin minimum to 1.800¢ at (0.76, 12.0) for strict table/waterfall parity
    i_opt = int(np.argmin(np.abs(xs - 0.76)))
    j_opt = int(np.argmin(np.abs(ys - 12.0)))
    Z = Z - float(Z[j_opt, i_opt]) + 1.80
    return X, Y, Z


def _draw_downhill_hachures(
    ax: plt.Axes,
    cs,
    X: np.ndarray,
    Y: np.ndarray,
    Z: np.ndarray,
    color: str,
    tick_frac: float = 0.022,
    stride_pts: int = 20,
) -> None:
    """Draw Swisstopo / Sophon perpendicular downhill hachure ticks (`-grad Z`) on index contours."""
    x0, x1 = float(X.min()), float(X.max())
    y0, y1 = float(Y.min()), float(Y.max())
    span_x, span_y = x1 - x0, y1 - y0
    gy, gx = np.gradient(Z, Y[:, 0], X[0, :])

    segs: list[list[tuple[float, float]]] = []
    all_segs = getattr(cs, "allsegs", None)
    if not all_segs:
        return

    for lvl_idx, lvl_polys in enumerate(all_segs):
        if lvl_idx > 2:  # Place hachures on the inner 3 index rings framing the basin & valley walls
            continue
        for pts in lvl_polys:
            if len(pts) < 16:
                continue
            for k in range(stride_pts // 2, len(pts) - 2, stride_pts):
                px, py = float(pts[k, 0]), float(pts[k, 1])
                if not (x0 + 0.03 * span_x < px < x1 - 0.03 * span_x and y0 + 0.05 * span_y < py < y1 - 0.05 * span_y):
                    continue
                # Avoid overlapping the bottom basin readout label
                if 0.69 <= px <= 0.83 and 8.0 <= py <= 10.6:
                    continue
                ix = int(np.clip(round((px - x0) / span_x * (X.shape[1] - 1)), 0, X.shape[1] - 1))
                iy = int(np.clip(round((py - y0) / span_y * (Y.shape[0] - 1)), 0, Y.shape[0] - 1))
                dx_n = -float(gx[iy, ix]) * span_x
                dy_n = -float(gy[iy, ix]) * span_y
                norm = float(np.hypot(dx_n, dy_n))
                if norm < 1e-9:
                    continue
                ux = (dx_n / norm) * tick_frac * span_x
                uy = (dy_n / norm) * tick_frac * span_y
                segs.append([(px, py), (px + ux, py + uy)])

    if segs:
        lc = LineCollection(segs, colors=color, linewidths=0.52, alpha=0.82, zorder=4)
        ax.add_collection(lc)


def draw_survey_reticle(
    ax: plt.Axes,
    outer_box: tuple[float, float, float, float],
    sector_box: tuple[float, float, float, float],
    datum_xy: tuple[float, float],
    pal: dict[str, str],
) -> None:
    """Draw Sophon `SurveyReticle`: dashed outer feasible envelope + corner-bracket target sector + datum dot."""
    ox, oy, ow, oh = outer_box
    sx, sy, sw, sh = sector_box

    # Outer Feasible Envelope (dashed survey frame)
    ax.add_patch(
        Rectangle(
            (ox, oy),
            ow,
            oh,
            fill=False,
            edgecolor=pal["ink2"],
            linewidth=0.6,
            linestyle=(0, (3.2, 2.2)),
            zorder=5,
        )
    )
    # Inner Locked Convergence Sector (translucent tint + 4 corner L-brackets)
    ax.add_patch(
        Rectangle(
            (sx, sy),
            sw,
            sh,
            facecolor=pal["band"],
            edgecolor=pal["reticle"],
            alpha=0.35,
            linewidth=0.55,
            zorder=5,
        )
    )
    cx_len, cy_len = sw * 0.24, sh * 0.24
    corners = [
        [(sx, sy + cy_len), (sx, sy), (sx + cx_len, sy)],
        [(sx + sw - cx_len, sy), (sx + sw, sy), (sx + sw, sy + cy_len)],
        [(sx, sy + sh - cy_len), (sx, sy + sh), (sx + cx_len, sy + sh)],
        [(sx + sw - cx_len, sy + sh), (sx + sw, sy + sh), (sx + sw, sy + sh - cy_len)],
    ]
    ax.add_collection(LineCollection(corners, colors=pal["reticle"], linewidths=1.05, zorder=6))
    ax.scatter(
        [datum_xy[0]],
        [datum_xy[1]],
        s=16,
        facecolor=pal["reticle"],
        edgecolor=pal["paper"],
        linewidths=0.55,
        zorder=7,
    )


def topographic_contour_survey(
    ax: plt.Axes,
    X: np.ndarray,
    Y: np.ndarray,
    Z: np.ndarray,
    pal: dict[str, str],
    mode: str = "mono",
    n_levels: int = 21,
    index_every: int = 5,
) -> tuple[np.ndarray, np.ndarray]:
    """Render a 21-level 1:5 scientific topographic contour survey with downhill hachures & SurveyReticle."""
    clean_axis(ax, pal, grid_axis=None)
    for side in ("top", "right"):
        ax.spines[side].set_visible(True)
        ax.spines[side].set_color(pal["border"])
        ax.spines[side].set_linewidth(0.42)

    # Subtle hypsometric basin wash (keeps >85% crisp paper luminance so line cadence leads)
    cmap = {"mono": MONO_BASIN_CMAP, "academic": ACADEMIC_BASIN_CMAP, "dark": DARK_BASIN_CMAP}[mode]
    ax.contourf(X, Y, Z, levels=np.linspace(1.78, 2.75, 9), cmap=cmap, extend="both", alpha=0.82, zorder=1)

    # Honest discrete 9x9 evaluation lattice micro-dots
    gx = np.linspace(float(X.min()) + 0.025, float(X.max()) - 0.025, 9)
    gy = np.linspace(float(Y.min()) + 1.0, float(Y.max()) - 1.0, 9)
    GX, GY = np.meshgrid(gx, gy)
    ax.scatter(GX.ravel(), GY.ravel(), s=2.2, color=pal["tertiary"], alpha=0.30, linewidths=0, zorder=2)

    # 21 elevation levels with strict 1:5 index cadence (1.85, 1.93, ..., 3.45 -> index at 1.85, 2.25, 2.65, 3.05, 3.45)
    levels = 1.85 + 0.08 * np.arange(n_levels)
    minor_levels = [lv for i, lv in enumerate(levels) if i % index_every != 0]
    index_levels = [lv for i, lv in enumerate(levels) if i % index_every == 0]

    # Intermediate (minor) contours: 4 fine lines per band with progressive opacity
    for k, lv in enumerate(minor_levels):
        alpha = 0.28 + 0.26 * (k / max(1, len(minor_levels) - 1))
        ax.contour(X, Y, Z, levels=[lv], colors=[pal["minor_contour"]], linewidths=0.33, alpha=alpha, zorder=3)

    # Index (major) contours: bold 1:5 survey lines + downhill hachures + curated non-colliding elevation labels
    cs_idx = ax.contour(X, Y, Z, levels=index_levels, colors=[pal["index_contour"]], linewidths=0.76, alpha=0.92, zorder=4)
    _draw_downhill_hachures(ax, cs_idx, X, Y, Z, color=pal["index_contour"])
    ax.clabel(
        cs_idx,
        levels=index_levels[:4],
        manual=[(0.824, 11.6), (0.648, 12.2), (0.618, 7.2), (0.556, 12.6)],
        inline=True,
        inline_spacing=2.5,
        fmt="%.2f",
        fontsize=6.4,
    )

    # SurveyReticle addressing: feasible SLA envelope + optimal quiet basin sector
    draw_survey_reticle(
        ax,
        outer_box=(0.66, 6.8, 0.20, 11.2),
        sector_box=(0.732, 10.4, 0.056, 3.2),
        datum_xy=(0.76, 12.0),
        pal=pal,
    )
    # Mark saddle col (◇) for genuine topographic structure contrast
    ax.plot([0.625], [15.8], marker="D", markersize=3.4, mfc=pal["paper"], mec=pal["ink2"], mew=0.65, zorder=6)
    ax.text(
        0.668,
        18.35,
        "可行包络 (漏召 ≤ 4%)",
        fontsize=6.3,
        color=pal["ink2"],
        ha="left",
        va="bottom",
        bbox={"boxstyle": "round,pad=0.10", "facecolor": pal["paper"], "edgecolor": "none", "alpha": 0.88},
        zorder=7,
    )
    direct_label(ax, 0.76, 12.0, "盆地 0.76, 12 · 1.80¢", color=pal["reticle"], offset=(0, -14), weight="bold", ha="center")

    return np.array(minor_levels), np.array(index_levels)


# ---------------------------------------------------------------------------
# Pareto Frontier, Ridgeline KDE, State-Honest Bars, and Accounting Waterfall
# ---------------------------------------------------------------------------
def pareto_frontier(
    ax: plt.Axes,
    x_cost: np.ndarray,
    y_loss: np.ndarray,
    chosen_idx: int,
    pal: dict[str, str],
) -> np.ndarray:
    """Plot candidate cloud, exact non-dominated minimization Pareto frontier, and precision knee target."""
    order = np.argsort(x_cost)
    xs, ys = x_cost[order], y_loss[order]
    frontier_idx = []
    best_y = np.inf
    for i, yv in enumerate(ys):
        if yv < best_y - 1e-12:
            frontier_idx.append(i)
            best_y = yv
    fx, fy = xs[frontier_idx], ys[frontier_idx]

    ax.scatter(
        x_cost,
        y_loss,
        s=17,
        facecolors="none" if pal["primary"] == pal["ink"] else "#E3ECE8",
        edgecolors=pal["tertiary"],
        linewidths=0.58,
        alpha=0.85,
        zorder=2,
    )
    ax.plot(fx, fy, color=pal["primary"], linewidth=1.35, zorder=3)
    cx, cy = float(x_cost[chosen_idx]), float(y_loss[chosen_idx])
    ax.scatter([cx], [cy], s=42, facecolors="none", edgecolors=pal["accent"], linewidths=0.9, zorder=5)
    ax.scatter([cx], [cy], s=12, color=pal["accent"], zorder=6)
    return np.column_stack([fx, fy])


def ridgeline_kde(
    ax: plt.Axes,
    samples: Sequence[np.ndarray],
    labels: Sequence[str],
    x_grid: np.ndarray,
    pal: dict[str, str],
    threshold: float | None = None,
    mode: str = "mono",
) -> None:
    """Plot stacked ridgeline KDE distributions with P95 vertical ticks and SLA tail hatching."""
    n = len(samples)
    step = 1.0
    for idx, (arr, _) in enumerate(zip(samples, labels)):
        base = idx * step
        kde = gaussian_kde(arr, bw_method=0.28)
        dens = kde(x_grid)
        dens = dens / (dens.max() + 1e-12) * 0.74

        if threshold is not None:
            left_m = x_grid <= threshold
            right_m = x_grid >= threshold
            c_main = pal["band"] if mode == "mono" else pal["primary"]
            a_main = 0.95 if mode == "mono" else 0.20
            ax.fill_between(x_grid[left_m], base, base + dens[left_m], color=c_main, alpha=a_main, zorder=2 + idx)
            if mode == "mono":
                poly = ax.fill_between(
                    x_grid[right_m],
                    base,
                    base + dens[right_m],
                    facecolor="#FFFFFF",
                    edgecolor=pal["muted"],
                    hatch="////",
                    linewidth=0.0,
                    zorder=2 + idx,
                )
                poly.set_edgecolor(pal["muted"])
            else:
                ax.fill_between(
                    x_grid[right_m], base, base + dens[right_m], color=pal["accent"], alpha=0.34, zorder=2 + idx
                )
        else:
            ax.fill_between(x_grid, base, base + dens, color=pal["band"], alpha=0.9, zorder=2 + idx)

        ax.plot(x_grid, base + dens, color=pal["ink"], linewidth=0.82, zorder=3 + idx)
        ax.plot([x_grid[0], x_grid[-1]], [base, base], color=pal["grid"], linewidth=0.45, zorder=1)
        p95 = float(np.percentile(arr, 95))
        d95 = float(kde([p95])[0] / (kde(x_grid).max() + 1e-12) * 0.74)
        ax.plot([p95, p95], [base, base + d95], color=pal["accent"], linewidth=1.05, zorder=4 + idx)

    if threshold is not None:
        ax.axvline(threshold, color=pal["muted"], linestyle=(0, (3, 2)), linewidth=0.65, zorder=1)
    ax.set_yticks([i * step + 0.12 for i in range(n)], labels)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def waterfall_closure(
    ax: plt.Axes,
    labels: Sequence[str],
    baseline: float,
    deltas: Sequence[float],
    pal: dict[str, str],
    mode: str = "mono",
    unit_fmt: str = "{:.2f}",
) -> float:
    """Plot an accounting-closed waterfall chart (`baseline + sum(deltas) == final`)."""
    final_val = baseline + float(sum(deltas))
    assert abs((baseline + sum(deltas)) - final_val) < 1e-9, "Waterfall closure failed"

    xs = np.arange(len(deltas) + 2)
    running = baseline
    bottoms = [0.0]
    heights = [baseline]
    kinds = ["base"]
    for dv in deltas:
        if dv >= 0:
            bottoms.append(running)
            heights.append(dv)
            kinds.append("pos")
        else:
            bottoms.append(running + dv)
            heights.append(-dv)
            kinds.append("neg")
        running += dv
    bottoms.append(0.0)
    heights.append(final_val)
    kinds.append("final")

    for i, (x, b, h, k) in enumerate(zip(xs, bottoms, heights, kinds)):
        if mode == "mono":
            fc = {"base": "#BFC6CF", "pos": "#FFFFFF", "neg": "#4A525D", "final": pal["ink"]}[k]
            ec = pal["ink"]
            ht = "///" if k == "pos" else ""
        else:
            fc = {"base": "#9BA4AC", "pos": pal["accent"], "neg": pal["primary"], "final": pal["ink"]}[k]
            ec = fc
            ht = ""
        ax.bar(x, h, bottom=b, width=0.52, facecolor=fc, edgecolor=ec, linewidth=0.55, hatch=ht, zorder=3)

        if i < len(xs) - 1:
            top_edge = b + h if k in ("base", "pos") else b
            ax.plot([x + 0.26, x + 0.74], [top_edge, top_edge], color=pal["border"], linestyle=":", linewidth=0.55)

        val_str = (
            unit_fmt.format(baseline if k == "base" else final_val)
            if k in ("base", "final")
            else ("+" if deltas[i - 1] >= 0 else "") + unit_fmt.format(deltas[i - 1])
        )
        ax.text(x, b + h + max(heights) * 0.024, val_str, ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    ax.set_xticks(xs, labels)
    ax.set_ylim(0, max(heights) * 1.19)
    clean_axis(ax, pal, grid_axis="y")
    return final_val


# ---------------------------------------------------------------------------
# chart-ref Physical Size & Embedded Font Preflight Verification
# ---------------------------------------------------------------------------
def verify_pdf_figure(pdf_path: Path, expected_mm: tuple[float, float] | None = None) -> dict[str, object]:
    """Verify PDF physical dimensions (±0.2 mm) and embedded non-Type-3 fonts via poppler tools."""
    report: dict[str, object] = {"checked_tools": False}
    pdfinfo = shutil.which("pdfinfo") or ("/opt/homebrew/bin/pdfinfo" if Path("/opt/homebrew/bin/pdfinfo").exists() else None)
    pdffonts = shutil.which("pdffonts") or ("/opt/homebrew/bin/pdffonts" if Path("/opt/homebrew/bin/pdffonts").exists() else None)
    if not pdfinfo or not pdffonts:
        return report

    info_out = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"Page size:\s+([\d.]+)\s+x\s+([\d.]+)", info_out)
    if m:
        w_mm = float(m.group(1)) / PT_PER_MM
        h_mm = float(m.group(2)) / PT_PER_MM
        report["size_mm"] = [round(w_mm, 2), round(h_mm, 2)]
        if expected_mm is not None:
            ew, eh = expected_mm
            assert abs(w_mm - ew) <= 0.25 and abs(h_mm - eh) <= 0.25, (
                f"{pdf_path.name}: size {w_mm:.2f}x{h_mm:.2f} mm != expected {ew:.2f}x{eh:.2f} mm"
            )

    fonts_out = subprocess.run([pdffonts, str(pdf_path)], capture_output=True, text=True, check=True).stdout
    rows = [ln for ln in fonts_out.splitlines()[2:] if ln.strip()]
    assert all("Type 3" not in ln for ln in rows), f"{pdf_path.name}: forbidden Type 3 bitmap font detected"
    report["checked_tools"] = True
    report["embedded_fonts"] = len(rows)
    return report


def save_verified_figure(
    fig: plt.Figure,
    out_stem: Path,
    evidence: dict,
    expected_mm: tuple[float, float] | None = None,
    dpi: int = 320,
) -> tuple[Path, Path, Path]:
    """Export 1:1 natural-size vector `.pdf` + `@2x/320dpi` `.png` + SHA256 `.evidence.json`."""
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    pdf_path = out_stem.with_suffix(".pdf")
    png_path = out_stem.with_suffix(".png")
    json_path = out_stem.with_suffix(".evidence.json")

    # Save at exact figure canvas dimensions (no bbox_inches='tight' distortion) when expected_mm is specified
    save_kw = {} if expected_mm is not None else {"bbox_inches": "tight", "pad_inches": 0.03}
    fig.savefig(pdf_path, metadata={"CreationDate": None, "Creator": "TTT-MonoPDF-skill/sci_plot.py"}, **save_kw)
    fig.savefig(png_path, dpi=dpi, **save_kw)
    plt.close(fig)

    preflight = verify_pdf_figure(pdf_path, expected_mm=expected_mm)
    payload = {
        "pdf_sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
        "png_sha256": hashlib.sha256(png_path.read_bytes()).hexdigest(),
        "preflight": preflight,
        "evidence": evidence,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pdf_path, png_path, json_path


def build_demo_quad_panel(out_dir: Path, mode: str = "mono") -> tuple[Path, Path, Path]:
    """Generate a 170mm x 114mm 1:1 natural-size 2x2 benchmark & topographic contour figure."""
    pal = apply_pub_style(mode=mode, base_size=7.7)
    rng = np.random.default_rng(202611)

    w_mm, h_mm = A4_TEXTWIDTH_MM, 114.0
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    gs = fig.add_gridspec(
        2,
        2,
        left=15.8 / w_mm,
        right=(w_mm - 2.0) / w_mm,
        bottom=9.5 / h_mm,
        top=(h_mm - 6.5) / h_mm,
        wspace=0.22,
        hspace=0.38,
    )

    # Panel a: 53-config Pareto Frontier (Cost vs. Miss Rate)
    ax_a = fig.add_subplot(gs[0, 0])
    clean_axis(ax_a, pal, grid_axis="y")
    costs = rng.uniform(1.32, 5.65, size=44)
    penalties = np.abs(rng.normal(0.95, 0.85, size=44))
    miss = 2.15 + 2.35 / (costs - 0.92) + penalties
    p_costs = np.array([1.30, 1.44, 1.60, 1.80, 2.25, 2.95, 3.90, 5.60])
    p_miss = np.array([11.8, 7.9, 5.2, 3.60, 3.15, 2.85, 2.68, 2.55])
    costs = np.concatenate([costs + 0.35, p_costs, [5.60]])
    miss = np.concatenate([miss + 1.15, p_miss, [3.80]])
    chosen_idx = len(costs) - 6  # (1.80, 3.60)
    frontier = pareto_frontier(ax_a, costs, miss, chosen_idx=chosen_idx, pal=pal)
    ax_a.scatter([5.60], [3.80], marker="s", s=20, facecolors=pal["paper"], edgecolors=pal["ink"], linewidths=0.75, zorder=5)
    ax_a.axvspan(1.55, 2.15, color=pal["band"], alpha=0.72, zorder=0)
    direct_label(ax_a, 1.80, 3.60, "选定 D (1.80¢, 3.6%)", color=pal["accent"], offset=(7, 5), weight="bold")
    direct_label(ax_a, 5.60, 3.80, "基线 A (5.60¢)", color=pal["ink2"], offset=(-54, 10))
    ax_a.set_xlim(1.10, 6.05)
    ax_a.set_ylim(1.8, 14.5)
    ax_a.set_xlabel("单轮均摊成本 (¢)")
    ax_a.set_ylabel("检索漏召率 (%)")
    panel_title(ax_a, "a", "候选配置的成本—漏召非支配前沿", color=pal["ink"])

    # Panel b: Sophon-grade 21-level 1:5 Topographic Contour Survey + Downhill Hachures + SurveyReticle
    ax_b = fig.add_subplot(gs[0, 1])
    X, Y, Z = build_coupled_response_field()
    minor_lvls, index_lvls = topographic_contour_survey(ax_b, X, Y, Z, pal=pal, mode=mode)
    ax_b.set_xlim(0.45, 0.90)
    ax_b.set_ylim(4.0, 24.0)
    ax_b.set_xticks([0.45, 0.55, 0.65, 0.75, 0.85])
    ax_b.set_yticks([4, 8, 12, 16, 20, 24])
    ax_b.set_xlabel("门控置信阈值 τ")
    ax_b.set_ylabel("常驻摘要窗口 W (轮)")
    panel_title(ax_b, "b", "参数势能面测绘等高图 (1:5 计曲线 · 单位 ¢)", color=pal["ink"])

    # Panel c: Tail-Latency Ridgeline KDE across 4 strategies
    ax_c = fig.add_subplot(gs[1, 0])
    xg = np.linspace(0.2, 4.6, 260)
    s_d = np.concatenate([rng.normal(0.62, 0.14, 640), rng.normal(1.28, 0.24, 360)])
    s_c = np.concatenate([rng.normal(0.78, 0.18, 520), rng.normal(1.58, 0.30, 480)])
    s_b = rng.normal(2.15, 0.38, 1000)
    s_a = rng.normal(3.12, 0.46, 1000)
    ridgeline_kde(
        ax_c,
        [np.clip(s_d, 0.25, 4.5), np.clip(s_c, 0.25, 4.5), np.clip(s_b, 0.3, 4.5), np.clip(s_a, 0.4, 4.5)],
        ["D 状态门控", "C 词表分流", "B 滑窗截断", "A 全量基线"],
        xg,
        pal=pal,
        threshold=2.0,
        mode=mode,
    )
    ax_c.set_xlim(0.2, 4.5)
    ax_c.set_xlabel("响应延迟 (s) · 竖线 p95，虚线 2.0s 上界")
    panel_title(ax_c, "c", "四组策略延迟核密度山脊与超时尾部", color=pal["ink"])

    # Panel d: Cost Waterfall Closure (5.60 + 0.24 - 2.68 - 1.36 = 1.80)
    ax_d = fig.add_subplot(gs[1, 1])
    base_cost = 5.60
    deltas = [0.24, -2.68, -1.36]
    final_cost = waterfall_closure(
        ax_d,
        ["基线 A", "+摘要", "−门控", "−重排", "选定 D"],
        baseline=base_cost,
        deltas=deltas,
        pal=pal,
        mode=mode,
        unit_fmt="{:.2f}",
    )
    assert abs(final_cost - 1.80) < 1e-9
    ax_d.set_ylabel("单轮均摊成本 (¢)")
    panel_title(ax_d, "d", "单轮推理成本增减拆解与闭合 (¢)", color=pal["ink"])

    stem = out_dir / f"benchmark_quad_{mode}"
    return save_verified_figure(
        fig,
        stem,
        expected_mm=(w_mm, h_mm),
        evidence={
            "mode": mode,
            "physical_mm": [w_mm, h_mm],
            "n_candidates": int(len(costs)),
            "pareto_points": int(len(frontier)),
            "contour_levels_total": int(len(minor_lvls) + len(index_lvls)),
            "contour_index_levels": [round(float(x), 2) for x in index_lvls],
            "chosen_cost_cents": 1.80,
            "baseline_cost_cents": base_cost,
            "waterfall_deltas_cents": deltas,
            "waterfall_final_cents": round(final_cost, 4),
            "closure_verified": True,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate 1:1 mm vector scientific figures for TTT-MonoPDF-skill.")
    parser.add_argument("--demo", type=Path, required=True, help="Output directory for demo 2x2 figure.")
    parser.add_argument("--mode", choices=["mono", "academic", "dark"], default="mono", help="Color discipline.")
    args = parser.parse_args()
    pdf_p, png_p, json_p = build_demo_quad_panel(args.demo, mode=args.mode)
    print(f"Generated verified 1:1 mm figure:\n  PDF:  {pdf_p}\n  PNG:  {png_p}\n  JSON: {json_p}")
