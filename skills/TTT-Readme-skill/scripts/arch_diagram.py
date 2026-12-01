#!/usr/bin/env python3
"""Legacy builder; prefer cartograph.py (declarative spec, measured text, embedded font, legend).

Composable primitives for transparent dual-theme SVG architecture & tree diagrams.

Generates paired `arch-dark.svg` and `arch-light.svg` files with a transparent SVG root
(`rgba(0,0,0,0)`) so architecture diagrams sit natively on GitHub Dark (#0d1117),
Dark Dimmed (#22272e), and Light (#ffffff) surfaces without jarring opaque background boxes.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class ArchPalette:
    light: bool
    ink: str
    sub: str
    muted: str
    accent: str
    accent_fill: str
    accent_stroke: str
    card_fill: str
    card_fill_alt: str
    card_stroke: str
    line: str
    pill_fill: str


def make_palette(
    light: bool,
    accent_dark: str = "#e0a96d",
    accent_light: str = "#9a6700",
) -> ArchPalette:
    if light:
        return ArchPalette(
            light=True,
            ink="#181c20",
            sub="#4b5563",
            muted="#6b7280",
            accent=accent_light,
            accent_fill=_hex_rgba(accent_light, 0.08),
            accent_stroke=_hex_rgba(accent_light, 0.42),
            card_fill="rgba(248, 250, 252, 0.90)",
            card_fill_alt="rgba(241, 245, 249, 0.78)",
            card_stroke="rgba(24, 28, 32, 0.14)",
            line="rgba(24, 28, 32, 0.24)",
            pill_fill="rgba(24, 28, 32, 0.055)",
        )
    return ArchPalette(
        light=False,
        ink="#edf2f7",
        sub="#9ca3af",
        muted="#6e7681",
        accent=accent_dark,
        accent_fill=_hex_rgba(accent_dark, 0.10),
        accent_stroke=_hex_rgba(accent_dark, 0.45),
        card_fill="rgba(22, 27, 34, 0.82)",
        card_fill_alt="rgba(18, 24, 33, 0.64)",
        card_stroke="rgba(240, 246, 252, 0.12)",
        line="rgba(240, 246, 252, 0.24)",
        pill_fill="rgba(240, 246, 252, 0.07)",
    )


def _hex_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha:.3f})"


class SvgArchCanvas:
    """Minimal builder for Swiss-editorial SVG topology, layered stack, and tree diagrams."""

    SANS = 'ui-sans-serif, -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif'
    MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'

    def __init__(self, width: int, height: int, pal: ArchPalette, title: str) -> None:
        self.width = width
        self.height = height
        self.pal = pal
        self.title = title
        self.elements: list[str] = []

    def eyebrow(self, x: float, y: float, text: str, anchor: str = "middle") -> None:
        self.elements.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family=\'{self.MONO}\' font-size="10.5" fill="{self.pal.muted}" '
            f'letter-spacing="1.4">{escape(text)}</text>'
        )

    def node_card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        path_tag: str = "",
        lines: tuple[str, ...] = (),
        accent: bool = False,
        rx: float = 9.0,
    ) -> None:
        fill = self.pal.accent_fill if accent else self.pal.card_fill
        stroke = self.pal.accent_stroke if accent else self.pal.card_stroke
        sw = 1.25 if accent else 1.0
        self.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        ty = y + 24
        self.elements.append(
            f'<text x="{x + 16:.1f}" y="{ty:.1f}" font-family=\'{self.SANS}\' '
            f'font-size="13.5" font-weight="600" fill="{self.pal.ink}">{escape(title)}</text>'
        )
        if path_tag:
            pw = max(54.0, len(path_tag) * 6.5 + 16.0)
            px = x + w - pw - 14
            self.elements.append(
                f'<rect x="{px:.1f}" y="{y + 11:.1f}" width="{pw:.1f}" height="19" rx="4" '
                f'fill="{self.pal.pill_fill}"/>'
            )
            self.elements.append(
                f'<text x="{px + pw / 2:.1f}" y="{y + 24:.1f}" text-anchor="middle" '
                f'font-family=\'{self.MONO}\' font-size="10.2" fill="{self.pal.accent}">{escape(path_tag)}</text>'
            )
        if lines:
            self.elements.append(
                f'<line x1="{x + 16:.1f}" y1="{y + 36:.1f}" x2="{x + w - 16:.1f}" y2="{y + 36:.1f}" '
                f'stroke="{self.pal.card_stroke}" stroke-width="0.9"/>'
            )
            for idx, ln in enumerate(lines):
                ly = y + 55 + idx * 18.5
                self.elements.append(
                    f'<text x="{x + 16:.1f}" y="{ly:.1f}" font-family=\'{self.SANS}\' '
                    f'font-size="11.6" fill="{self.pal.sub}">{escape(ln)}</text>'
                )

    def pill_node(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        sublabel: str = "",
        accent: bool = False,
    ) -> None:
        fill = self.pal.accent_fill if accent else self.pal.card_fill_alt
        stroke = self.pal.accent_stroke if accent else self.pal.card_stroke
        self.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )
        cx = x + w / 2
        if sublabel:
            self.elements.append(
                f'<text x="{cx:.1f}" y="{y + h / 2 - 3:.1f}" text-anchor="middle" '
                f'font-family=\'{self.SANS}\' font-size="12" font-weight="600" fill="{self.pal.ink}">{escape(label)}</text>'
            )
            self.elements.append(
                f'<text x="{cx:.1f}" y="{y + h / 2 + 13:.1f}" text-anchor="middle" '
                f'font-family=\'{self.MONO}\' font-size="10" fill="{self.pal.muted}">{escape(sublabel)}</text>'
            )
        else:
            self.elements.append(
                f'<text x="{cx:.1f}" y="{y + h / 2 + 4:.1f}" text-anchor="middle" '
                f'font-family=\'{self.SANS}\' font-size="12" font-weight="600" fill="{self.pal.ink}">{escape(label)}</text>'
            )

    def connector(
        self,
        points: list[tuple[float, float]],
        arrow: bool = True,
        accent: bool = False,
        dashed: bool = False,
    ) -> None:
        d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(points))
        stroke = self.pal.accent if accent else self.pal.line
        marker = f' marker-end="url(#arr-{"acc" if accent else "ink"})"' if arrow else ""
        dash = ' stroke-dasharray="4 3"' if dashed else ""
        sw = 1.35 if accent else 1.1
        self.elements.append(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash}{marker}/>'
        )

    def caption(self, x: float, y: float, text: str, anchor: str = "middle", mono: bool = True) -> None:
        ff = self.MONO if mono else self.SANS
        self.elements.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family=\'{ff}\' font-size="10.5" fill="{self.pal.muted}">{escape(text)}</text>'
        )

    def render(self) -> str:
        body = "\n  ".join(self.elements)
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" role="img">
  <title>{escape(self.title)}</title>
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{self.pal.line}"/>
    </marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{self.pal.accent}"/>
    </marker>
  </defs>
  {body}
</svg>
"""


def export_arch_svg_pair(
    builder: Callable[[ArchPalette], SvgArchCanvas],
    out_dir: str | Path,
    stem: str = "arch",
    accent_dark: str = "#e0a96d",
    accent_light: str = "#9a6700",
) -> tuple[Path, Path]:
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    dark_path = dest / f"{stem}-dark.svg"
    light_path = dest / f"{stem}-light.svg"
    dark_path.write_text(builder(make_palette(False, accent_dark, accent_light)).render(), encoding="utf-8")
    light_path.write_text(builder(make_palette(True, accent_dark, accent_light)).render(), encoding="utf-8")
    return dark_path, light_path
