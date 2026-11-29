#!/usr/bin/env python3
"""Compose Swiss-editorial transparent exhibition panels (dark + light pairs) for GitHub READMEs.

v4 Features:
- True typographic baseline positioning (`anchor="ls"` / `"rs"`) so left display titles and right pull-quotes lock onto the exact same horizontal baseline (`y = 268`).
- 1800px transparent RGBA outer canvas + same-polarity internal stages + 5% project accent.
- Clean vertical rhythm with generous breathing room and no cramped bottom caption sandwiches.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

SKILL_ROOT = Path(__file__).resolve().parents[1]
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"

WIDTH = 1800
MARGIN = 80
INNER_WIDTH = WIDTH - 2 * MARGIN  # 1640
DISPLAY_SIZE = 168
CAPTION_SIZE = 22
HERO_RADIUS = 14
DETAIL_RADIUS = 10
MASTHEAD_BASELINE = 268
HERO_TOP = 352


def palette(
    light: bool = False,
    accent_dark: str = "#e0a96d",
    accent_light: str = "#9a6700",
) -> dict[str, str]:
    if light:
        return {
            "ink": "#1f2328",
            "muted": "#57606a",
            "rail": "#d0d7de",
            "frame": "#b7bec6",
            "stage": "#f7f9fc",
            "card": "#ffffff",
            "accent": accent_light,
        }
    return {
        "ink": "#e6edf3",
        "muted": "#8b949e",
        "rail": "#26303c",
        "frame": "#3d4652",
        "stage": "#10151d",
        "card": "#151c26",
        "accent": accent_dark,
    }


def load_font(face: str, size: int) -> ImageFont.FreeTypeFont:
    font_map = {
        "display": "BigShoulders-Bold.ttf",
        "serif": "CrimsonPro-Italic.ttf",
        "mono": "DMMono-Regular.ttf",
    }
    filename = font_map.get(face, face)
    return ImageFont.truetype(str(FONTS_DIR / filename), size)


def tint_monochrome_surface(
    img: Image.Image,
    light: bool = False,
    dark_paper: tuple[int, int, int] = (16, 21, 29),
    dark_ink: tuple[int, int, int] = (230, 237, 243),
    light_paper: tuple[int, int, int] = (247, 249, 252),
    light_ink: tuple[int, int, int] = (24, 29, 36),
) -> Image.Image:
    """Remap a grayscale/monochrome white-paper image onto a harmonious dark or soft-light surface."""
    gray = img.convert("L")
    paper = light_paper if light else dark_paper
    ink = light_ink if light else dark_ink
    lut_r, lut_g, lut_b = [], [], []
    for v in range(256):
        t = v / 255.0
        lut_r.append(round(ink[0] * (1.0 - t) + paper[0] * t))
        lut_g.append(round(ink[1] * (1.0 - t) + paper[1] * t))
        lut_b.append(round(ink[2] * (1.0 - t) + paper[2] * t))
    return Image.merge("RGB", (gray.point(lut_r), gray.point(lut_g), gray.point(lut_b)))


def draw_frame(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int = HERO_RADIUS,
    cut: int = 0,
    color: str = "#3d4652",
) -> None:
    """Apply rounded/chamfered alpha silhouette and 3x-supersampled 1px antialiased border."""
    x, y, width, height = box
    scale = 3
    size = (width * scale, height * scale)

    def silhouette(inset: int) -> Image.Image:
        mask = Image.new("L", size, 0)
        draw = ImageDraw.Draw(mask)
        right, bottom = size[0] - 1, size[1] - 1
        draw.rounded_rectangle(
            (inset, inset, right - inset, bottom - inset),
            radius=max(0, radius * scale - inset),
            fill=255,
        )
        if cut:
            diagonal = cut * scale + round(inset * 1.414)
            draw.polygon(
                [(right, bottom - diagonal), (right - diagonal, bottom), (right, bottom)],
                fill=0,
            )
        return mask

    outer = silhouette(0)
    inner = silhouette(3)
    alpha = outer.resize((width, height), Image.Resampling.LANCZOS)
    region = canvas.crop((x, y, x + width, y + height))
    region.putalpha(alpha)
    canvas.paste(region, (x, y))

    border = Image.new("RGBA", size, color)
    border.putalpha(ImageChops.subtract(outer, inner))
    canvas.alpha_composite(border.resize((width, height), Image.Resampling.LANCZOS), (x, y))


class EditorialPanel:
    """Baseline-locked builder for a 1800px-wide transparent magazine exhibition panel."""

    def __init__(
        self,
        height: int,
        light: bool = False,
        accent_dark: str = "#e0a96d",
        accent_light: str = "#9a6700",
    ) -> None:
        self.light = light
        self.colors = palette(light, accent_dark=accent_dark, accent_light=accent_light)
        self.canvas = Image.new("RGBA", (WIDTH, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.canvas)

    def text(
        self,
        xy: tuple[float, float],
        value: str,
        size: int = CAPTION_SIZE,
        face: str = "mono",
        color: str | None = None,
        align: str = "left",
        baseline: bool = True,
    ) -> None:
        f = load_font(face, size)
        fill = self.colors.get(color, color) if color else self.colors["ink"]
        if baseline:
            anchor = {"left": "ls", "center": "ms", "right": "rs"}[align]
            self.draw.text(xy, value, font=f, fill=fill, anchor=anchor)
        else:
            x, y = xy
            if align == "right":
                x -= f.getlength(value)
            elif align == "center":
                x -= f.getlength(value) / 2
            self.draw.text((x, y), value, font=f, fill=fill)

    def rail_header(self, left: str, right: str, baseline_y: int = 62, rule_y: int = 86) -> None:
        self.draw.rectangle((MARGIN, baseline_y - 14, MARGIN + 10, baseline_y - 4), fill=self.colors["accent"])
        self.text((MARGIN + 22, baseline_y), left, size=22, face="mono", color="muted", baseline=True)
        self.text((WIDTH - MARGIN, baseline_y), right, size=22, face="mono", color="muted", align="right", baseline=True)
        self.draw.line((MARGIN, rule_y, WIDTH - MARGIN, rule_y), fill=self.colors["rail"], width=2)
        self.draw.line((MARGIN, rule_y, MARGIN + 56, rule_y), fill=self.colors["accent"], width=2)

    def masthead(
        self,
        title: str,
        quote: str | None = None,
        kicker: str | None = None,
        baseline_y: int = MASTHEAD_BASELINE,
        title_size: int = DISPLAY_SIZE,
        title_leading: int = 152,
        quote_x: int = 1080,
        quote_size: int = 56,
    ) -> None:
        """Lock both the left giant title and right quote+kicker block to `baseline_y`."""
        t_lines = title.split("\n")
        total_t = len(t_lines)
        for idx, line in enumerate(t_lines):
            by = baseline_y - (total_t - 1 - idx) * title_leading
            self.text((MARGIN - 4, by), line, size=title_size, face="display", color="ink", baseline=True)

        right_cursor_y = baseline_y
        if kicker:
            k_lines = kicker.split("\n")
            for idx in range(len(k_lines) - 1, -1, -1):
                self.text((quote_x, right_cursor_y), k_lines[idx], size=22, face="mono", color="muted", baseline=True)
                right_cursor_y -= 34
            right_cursor_y -= 24  # crisp gap between quote baseline and kicker cap-height

        if quote:
            q_lines = quote.split("\n")
            step = round(quote_size * 1.15)
            for idx in range(len(q_lines) - 1, -1, -1):
                self.text((quote_x, right_cursor_y), q_lines[idx], size=quote_size, face="serif", color="ink", baseline=True)
                right_cursor_y -= step

    def picture(
        self,
        source: Image.Image | str | Path,
        box: tuple[int, int, int, int],
        radius: int = HERO_RADIUS,
        cut: int = 0,
        fit: str = "cover",
        bg: str | None = None,
        centering: tuple[float, float] = (0.5, 0.5),
        dim: float = 1.0,
    ) -> None:
        img = Image.open(source) if isinstance(source, (str, Path)) else source
        x, y, w, h = box
        stage_bg = bg or self.colors["stage"]
        if fit == "contain":
            tile = Image.new("RGBA", (w, h), stage_bg)
            contained = ImageOps.contain(img.convert("RGBA"), (w, h), method=Image.Resampling.LANCZOS)
            ox = (w - contained.width) // 2
            oy = (h - contained.height) // 2
            tile.alpha_composite(contained, (ox, oy))
        elif fit == "top":
            tile = Image.new("RGBA", (w, h), stage_bg)
            rgba = img.convert("RGBA")
            scaled_h = max(1, round(rgba.height * (w / rgba.width)))
            resized = rgba.resize((w, scaled_h), Image.Resampling.LANCZOS)
            cropped = resized.crop((0, 0, w, min(h, scaled_h)))
            tile.alpha_composite(cropped, (0, 0))
        else:
            tile = ImageOps.fit(img.convert("RGBA"), (w, h), method=Image.Resampling.LANCZOS, centering=centering)
        if dim < 1.0:
            veil = Image.new("RGBA", (w, h), stage_bg)
            tile = Image.blend(veil, tile.convert("RGBA"), max(0.0, min(1.0, dim)))
        self.canvas.paste(tile, (x, y))
        draw_frame(self.canvas, box, radius=radius, cut=cut, color=self.colors["frame"])

    def before_after_split(
        self,
        before_src: Image.Image | str | Path,
        after_src: Image.Image | str | Path,
        y: int,
        height: int = 620,
        before_label: str = "BEFORE · RAW MARKDOWN",
        after_label: str = "AFTER · EDITORIAL README",
        before_width: int = 640,
        gap: int = 44,
        fit: str = "top",
        dim_before: float = 0.86,
        bg: str | None = None,
    ) -> int:
        """Render a same-polarity Before -> After comparison row across the full 1640px inner width."""
        after_x = MARGIN + before_width + gap
        after_width = WIDTH - MARGIN - after_x
        label_y = y - 18

        self.text((MARGIN, label_y), before_label, size=20, face="mono", color="muted", baseline=True)
        self.draw.rectangle((after_x, label_y - 13, after_x + 9, label_y - 4), fill=self.colors["accent"])
        self.text((after_x + 20, label_y), after_label, size=20, face="mono", color="ink", baseline=True)

        self.picture(
            before_src,
            (MARGIN, y, before_width, height),
            radius=DETAIL_RADIUS,
            cut=0,
            fit=fit,
            bg=bg,
            dim=dim_before,
        )
        cx = MARGIN + before_width + gap // 2
        cy = y + height // 2
        self.draw.line((cx - 10, cy, cx + 8, cy), fill=self.colors["muted"], width=2)
        self.draw.polygon([(cx + 11, cy), (cx + 4, cy - 5), (cx + 4, cy + 5)], fill=self.colors["muted"])

        self.picture(
            after_src,
            (after_x, y, after_width, height),
            radius=HERO_RADIUS,
            cut=22,
            fit=fit,
            bg=bg,
            dim=1.0,
        )
        return y + height

    def caption(self, xy: tuple[float, float], value: str, size: int = 21, align: str = "left") -> None:
        """Place figure caption on typographic baseline `xy[1]` (recommended: frame_bottom + 42)."""
        self.text(xy, value, size=size, face="mono", color="muted", align=align, baseline=True)

    def timeline_rail(self, y: int, stages: list[str]) -> None:
        """Optional bottom execution trace rail (leave >= 96px below caption baseline)."""
        self.draw.line((MARGIN, y, WIDTH - MARGIN, y), fill=self.colors["rail"], width=2)
        if not stages:
            return
        n = len(stages)
        if n == 1:
            self.draw.ellipse((MARGIN, y - 6, MARGIN + 12, y + 6), fill=self.colors["accent"])
            self.caption((MARGIN, y + 40), stages[0], size=21)
            return
        last_w = load_font("mono", 21).getlength(stages[-1])
        end_x = round(WIDTH - MARGIN - max(last_w, 12))
        span = max(200, end_x - MARGIN)
        step = span / (n - 1)
        for idx, label in enumerate(stages):
            x = round(MARGIN + idx * step)
            dot_col = self.colors["accent"] if idx == 0 else self.colors["muted"]
            self.draw.ellipse((x, y - 6, x + 12, y + 6), fill=dot_col)
            self.caption((x, y + 40), label, size=21)


def export_pair(
    builder: Callable[[bool], EditorialPanel | Image.Image],
    out_dir: str | Path,
    name: str,
) -> tuple[Path, Path]:
    """Render both `<name>.png` (dark) and `<name>-light.png` (light) in one call."""
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    outputs = []
    for light, suffix in [(False, ""), (True, "-light")]:
        result = builder(light)
        im = result.canvas if isinstance(result, EditorialPanel) else result
        target = dest / f"{name}{suffix}.png"
        im.save(target, optimize=True)
        outputs.append(target)
    return outputs[0], outputs[1]


def build_from_spec(spec_path: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base = spec_path.parent

    def _build(light: bool) -> EditorialPanel:
        panel = EditorialPanel(
            height=spec["height"],
            light=light,
            accent_dark=spec.get("accent_dark", "#e0a96d"),
            accent_light=spec.get("accent_light", "#9a6700"),
        )
        if "rail_header" in spec:
            rh = spec["rail_header"]
            panel.rail_header(rh["left"], rh["right"], baseline_y=rh.get("baseline_y", 62), rule_y=rh.get("rule_y", 86))
        if "masthead" in spec:
            mh = spec["masthead"]
            panel.masthead(
                title=mh["title"],
                quote=mh.get("quote"),
                kicker=mh.get("kicker"),
                baseline_y=mh.get("baseline_y", MASTHEAD_BASELINE),
                title_size=mh.get("title_size", DISPLAY_SIZE),
                title_leading=mh.get("title_leading", 152),
                quote_x=mh.get("quote_x", 1080),
                quote_size=mh.get("quote_size", 56),
            )
        for pic in spec.get("pictures", []):
            src_key = "src_light" if (light and "src_light" in pic) else "src"
            src = Path(pic[src_key])
            if not src.is_absolute():
                src = base / src
            img = Image.open(src)
            if pic.get("tint_monochrome"):
                img = tint_monochrome_surface(img, light=light)
            panel.picture(
                img,
                tuple(pic["box"]),
                radius=pic.get("radius", HERO_RADIUS),
                cut=pic.get("cut", 0),
                fit=pic.get("fit", "cover"),
                bg=pic.get("bg"),
                dim=pic.get("dim", 1.0),
            )
        for ba in spec.get("before_after", []):
            b_key = "before_light" if (light and "before_light" in ba) else "before"
            a_key = "after_light" if (light and "after_light" in ba) else "after"
            b_src = Path(ba[b_key])
            a_src = Path(ba[a_key])
            if not b_src.is_absolute():
                b_src = base / b_src
            if not a_src.is_absolute():
                a_src = base / a_src
            panel.before_after_split(
                b_src,
                a_src,
                y=ba["y"],
                height=ba.get("height", 620),
                before_label=ba.get("before_label", "BEFORE · RAW MARKDOWN"),
                after_label=ba.get("after_label", "AFTER · EDITORIAL README"),
                before_width=ba.get("before_width", 640),
                gap=ba.get("gap", 44),
                fit=ba.get("fit", "top"),
                dim_before=ba.get("dim_before", 0.86),
                bg=ba.get("bg"),
            )
        for cap in spec.get("captions", []):
            panel.caption(tuple(cap["xy"]), cap["text"], size=cap.get("size", 21), align=cap.get("align", "left"))
        if "timeline_rail" in spec:
            tr = spec["timeline_rail"]
            panel.timeline_rail(tr["y"], tr["stages"])
        return panel

    out_dir = Path(spec["out_dir"])
    if not out_dir.is_absolute():
        out_dir = base / out_dir
    dark_path, light_path = export_pair(_build, out_dir, spec["name"])
    print(f"Exported: {dark_path} & {light_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build baseline-locked dark/light editorial README panels from a JSON spec.")
    parser.add_argument("spec", type=Path, help="Path to JSON panel specification.")
    args = parser.parse_args()
    build_from_spec(args.spec)
