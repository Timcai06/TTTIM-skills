#!/usr/bin/env python3
"""Pure-Python typographic, APCA contrast, caption, centering, alt, and repetition QA checks."""
from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

MOBILE_CONTENT_W = 358.0
DESKTOP_CONTENT_W = 838.0

SURFACES: dict[str, tuple[int, int, int]] = {
    "dark": (13, 17, 23),      # #0d1117
    "dimmed": (34, 39, 46),    # #22272e
    "light": (255, 255, 255),  # #ffffff
}

NAMED_COLORS: dict[str, tuple[int, int, int, float]] = {
    "black": (0, 0, 0, 1.0),
    "white": (255, 255, 255, 1.0),
    "red": (255, 0, 0, 1.0),
    "green": (0, 128, 0, 1.0),
    "blue": (0, 0, 255, 1.0),
    "gray": (128, 128, 128, 1.0),
    "grey": (128, 128, 128, 1.0),
}

IMG_ASSET_RE = re.compile(r'<img\b([^>]*?)\bsrc="(\./assets/[^"?]+)(?:\?[^"]*)?"([^>]*)>', re.I | re.S)
PICTURE_RE = re.compile(r"<picture\b[^>]*>.*?</picture>", re.I | re.S)
CENTER_TAG_RE = re.compile(r'<(?:p|h[1-6]|div)\b[^>]*\balign\s*=\s*["\']?center["\']?', re.I)
GENERIC_ALT_RE = re.compile(
    r"^(image|img|diagram|architecture|screenshot|架构图|截图|示意图)$", re.I
)


def is_cjk_char(ch: str) -> bool:
    if ord(ch) >= 0x2E80:
        return True
    return unicodedata.east_asian_width(ch) in ("F", "W")


def width_units(text: str) -> float:
    return sum(1.0 if is_cjk_char(ch) else 0.5 for ch in text)


def _strip_fences(md_text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in md_text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return "\n".join(out)


def parse_color(raw: str | None) -> tuple[int, int, int, float] | None:
    if not raw:
        return None
    s = raw.strip().lower()
    if s in ("none", "transparent", "inherit", "currentcolor") or s.startswith("url("):
        return None
    if s in NAMED_COLORS:
        return NAMED_COLORS[s]
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            r, g, b = (int(c * 2, 16) for c in h)
            return (r, g, b, 1.0)
        if len(h) == 4:
            r, g, b, a = (int(c * 2, 16) for c in h)
            return (r, g, b, a / 255.0)
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
        if len(h) == 8:
            return (
                int(h[0:2], 16),
                int(h[2:4], 16),
                int(h[4:6], 16),
                int(h[6:8], 16) / 255.0,
            )
        return None
    m = re.match(r"rgba?\(\s*(.+?)\s*\)$", s)
    if m:
        body = m.group(1).replace("/", ",")
        parts = [p.strip() for p in re.split(r"[\s,]+", body) if p.strip()]
        if len(parts) >= 3:
            def _chan(tok: str) -> int:
                if tok.endswith("%"):
                    return round(float(tok[:-1]) * 2.55)
                return round(float(tok))

            try:
                r, g, b = _chan(parts[0]), _chan(parts[1]), _chan(parts[2])
                a = 1.0
                if len(parts) >= 4:
                    a = float(parts[3][:-1]) / 100.0 if parts[3].endswith("%") else float(parts[3])
                return (
                    max(0, min(255, r)),
                    max(0, min(255, g)),
                    max(0, min(255, b)),
                    max(0.0, min(1.0, a)),
                )
            except ValueError:
                return None
    return None


def composite_over(fg: tuple[int, int, int, float], bg: tuple[int, int, int]) -> tuple[int, int, int]:
    r, g, b, a = fg
    if a >= 0.999:
        return (r, g, b)
    return (
        round(r * a + bg[0] * (1.0 - a)),
        round(g * a + bg[1] * (1.0 - a)),
        round(b * a + bg[2] * (1.0 - a)),
    )


def apca_lc(txt_rgb: tuple[int, int, int], bg_rgb: tuple[int, int, int]) -> float:
    """Compute APCA-W3 0.0.98G lightness contrast Lc."""
    def _y(rgb: tuple[int, int, int]) -> float:
        r, g, b = (max(0.0, min(255.0, float(c))) / 255.0 for c in rgb)
        y = 0.2126729 * (r ** 2.4) + 0.7151522 * (g ** 2.4) + 0.0721750 * (b ** 2.4)
        return y if y > 0.022 else y + (0.022 - y) ** 1.414

    yt = _y(txt_rgb)
    yb = _y(bg_rgb)
    if abs(yb - yt) < 0.0005:
        return 0.0
    if yb > yt:
        s = (yb ** 0.56 - yt ** 0.57) * 1.14
        lc = 0.0 if s < 0.1 else s - 0.027
    else:
        s = (yb ** 0.65 - yt ** 0.62) * 1.14
        lc = 0.0 if s > -0.1 else s + 0.027
    return lc * 100.0


def _parse_style(style_str: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for decl in style_str.split(";"):
        k, sep, v = decl.partition(":")
        if sep:
            props[k.strip().lower()] = v.strip()
    return props


def _parse_length(raw: str | None) -> float | None:
    if not raw:
        return None
    s = raw.strip().lower()
    for suffix in ("px", "pt"):
        if s.endswith(suffix):
            s = s[: -len(suffix)].strip()
    try:
        val = float(s)
        return val if val > 0 else None
    except ValueError:
        return None


def _svg_viewbox_size(svg: ET.Element) -> tuple[float, float] | None:
    vb = svg.get("viewBox", "").replace(",", " ").split()
    if len(vb) == 4:
        try:
            w, h = float(vb[2]), float(vb[3])
            if w > 0 and h > 0:
                return (w, h)
        except ValueError:
            pass
    w = _parse_length(svg.get("width"))
    h = _parse_length(svg.get("height"))
    if w and h:
        return (w, h)
    return None


def _parse_css_class_props(svg: ET.Element) -> dict[str, dict[str, str]]:
    """Extract simple `.cls { ... }` declarations from SVG <style> tags."""
    classes: dict[str, dict[str, str]] = {}
    for node in svg.iter():
        if node.tag.split("}")[-1] == "style" and node.text:
            for m in re.finditer(r"([^{}]+)\{([^}]*)\}", node.text):
                sel_part, body = m.group(1), m.group(2)
                props = _parse_style(body)
                for sel in sel_part.split(","):
                    sel = sel.strip()
                    if sel.startswith(".") and " " not in sel and ":" not in sel:
                        classes.setdefault(sel[1:], {}).update(props)
    return classes


def check_svg_typography(svg_path: Path) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    name = svg_path.name
    try:
        root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    except ET.ParseError as exc:
        return [("ERROR", f"[{name}] Invalid SVG: {exc}")]

    vb = _svg_viewbox_size(root)
    vb_w = vb[0] if vb else 840.0
    class_props = _parse_css_class_props(root)

    sizes: list[float] = []
    fills: list[str] = []
    missing_size_warned = False

    def _walk(node: ET.Element, inherited: dict[str, str]) -> None:
        nonlocal missing_size_warned
        tag = node.tag.split("}")[-1]
        if tag in ("defs", "title", "desc", "metadata", "style"):
            return
        props = dict(inherited)
        for cls in node.get("class", "").split():
            if cls in class_props:
                props.update(class_props[cls])
        for attr in ("font-size", "fill", "fill-opacity", "opacity"):
            if attr in node.attrib:
                props[attr] = node.attrib[attr]
        if "style" in node.attrib:
            props.update(_parse_style(node.attrib["style"]))

        if tag in ("text", "tspan"):
            has_direct_text = bool((node.text or "").strip())
            has_tail_in_text = tag == "text" and any((c.tail or "").strip() for c in node)
            if has_direct_text or has_tail_in_text:
                sz = _parse_length(props.get("font-size"))
                if sz is None:
                    if not missing_size_warned:
                        issues.append(("WARN", f"[{name}] SVG <{tag}> missing font-size; skipped in scale check."))
                        missing_size_warned = True
                else:
                    sizes.append(round(sz, 2))
                raw_fill = props.get("fill", "#000000")
                if raw_fill.strip().lower() not in ("none", "transparent") and not raw_fill.strip().lower().startswith("url("):
                    fills.append(raw_fill.strip())

        for child in node:
            _walk(child, props)

    _walk(root, {})

    if sizes:
        min_sz = min(sizes)
        eff_mobile = min_sz * MOBILE_CONTENT_W / vb_w
        eff_desktop = min_sz * DESKTOP_CONTENT_W / vb_w
        if eff_mobile < 5.5:
            issues.append(
                ("ERROR", f"[{name}] Mobile effective font size {eff_mobile:.1f}px (< 5.5px) from {min_sz:g}px in viewBox {vb_w:g}.")
            )
        elif eff_mobile < 6.5:
            issues.append(
                ("WARN", f"[{name}] Mobile effective font size {eff_mobile:.1f}px (< 6.5px) from {min_sz:g}px in viewBox {vb_w:g}.")
            )
        if eff_desktop < 9.0:
            issues.append(
                ("ERROR", f"[{name}] Desktop effective font size {eff_desktop:.1f}px (< 9.0px) from {min_sz:g}px in viewBox {vb_w:g}.")
            )

        distinct_sizes = sorted(set(sizes))
        if len(distinct_sizes) > 4:
            issues.append(
                ("WARN", f"[{name}] Too many SVG font sizes ({len(distinct_sizes)} > 4): {distinct_sizes}.")
            )
        for s1, s2 in zip(distinct_sizes, distinct_sizes[1:]):
            if s1 > 0 and (s2 / s1) < 1.15:
                issues.append(
                    ("WARN", f"[{name}] Cramped SVG type scale: {s1:g}px -> {s2:g}px (ratio {s2 / s1:.2f} < 1.15).")
                )

    distinct_fills = sorted(set(fills))
    if len(distinct_fills) > 5:
        issues.append(("WARN", f"[{name}] Too many SVG text fill colors ({len(distinct_fills)} > 5)."))

    is_light = name.endswith("-light.svg")
    target_surfaces = [("light", SURFACES["light"])] if is_light else [("dark", SURFACES["dark"]), ("dimmed", SURFACES["dimmed"])]
    worst: tuple[float, str, str] | None = None
    for raw_fill in distinct_fills:
        rgba = parse_color(raw_fill)
        if rgba is None:
            continue
        for surf_name, bg_rgb in target_surfaces:
            comp = composite_over(rgba, bg_rgb)
            alc = abs(apca_lc(comp, bg_rgb))
            if worst is None or alc < worst[0]:
                worst = (alc, raw_fill, surf_name)

    if worst is not None:
        alc, raw_fill, surf_name = worst
        if alc < 30.0:
            issues.append(("ERROR", f"[{name}] Low APCA contrast |Lc|={alc:.1f} (< 30) for fill '{raw_fill}' on {surf_name}."))
        elif alc < 45.0:
            issues.append(("WARN", f"[{name}] Marginal APCA contrast |Lc|={alc:.1f} (< 45) for fill '{raw_fill}' on {surf_name}."))

    return issues


def _is_section_plate(src: str) -> bool:
    return bool(re.search(r"/sec-[^/]+\.svg$", src, re.I))


def _find_figures_with_lines(md_text: str) -> list[tuple[int, int, str, str]]:
    """Return list of (start_line_idx, end_line_idx, block_text, first_src) outside code fences."""
    clean = _strip_fences(md_text)
    lines = clean.splitlines()
    offsets: list[int] = []
    pos = 0
    for ln in lines:
        offsets.append(pos)
        pos += len(ln) + 1

    def _char_to_line(idx: int) -> int:
        for i in range(len(offsets) - 1, -1, -1):
            if idx >= offsets[i]:
                return i
        return 0

    figures: list[tuple[int, int, str, str]] = []
    pic_spans: list[tuple[int, int]] = []
    for m in PICTURE_RE.finditer(clean):
        pic_spans.append((m.start(), m.end()))
        s_ln = _char_to_line(m.start())
        e_ln = _char_to_line(m.end())
        img_m = IMG_ASSET_RE.search(m.group(0))
        src = img_m.group(2) if img_m else ""
        if _is_section_plate(src):
            continue
        figures.append((s_ln, e_ln, m.group(0), src))

    for m in IMG_ASSET_RE.finditer(clean):
        if any(a <= m.start() < b for a, b in pic_spans):
            continue
        if _is_section_plate(m.group(2)):
            continue
        s_ln = _char_to_line(m.start())
        figures.append((s_ln, s_ln, m.group(0), m.group(2)))

    figures.sort(key=lambda item: item[0])
    return figures


def _extract_caption_after(lines: list[str], end_ln: int) -> tuple[str | None, bool]:
    """Find first <sub>...</sub> within next 6 non-blank lines before next figure or heading."""
    collected: list[str] = []
    non_blank = 0
    in_sub = False
    centered = False
    has_open_p_center = False

    # Also check if end_ln itself opens <p align="center"> or contains <sub>
    for i in range(max(0, end_ln), len(lines)):
        ln = lines[i]
        stripped = ln.strip()
        if i > end_ln and (re.match(r"^(#{1,6}\s|<h[1-6]\b|<picture\b)", stripped, re.I) or ("<img " in stripped and "./assets/" in stripped)):
            break
        if not stripped:
            if in_sub:
                continue
            continue
        if i > end_ln:
            non_blank += 1
            if non_blank > 6 and not in_sub:
                break
        if CENTER_TAG_RE.search(ln):
            has_open_p_center = True
        if "</p>" in ln.lower() and not in_sub and "<sub" not in ln.lower():
            has_open_p_center = False
        if "<sub" in ln.lower() and not in_sub:
            in_sub = True
            if has_open_p_center or CENTER_TAG_RE.search(ln):
                centered = True
        if in_sub:
            collected.append(ln)
            if "</sub>" in ln.lower():
                break

    if not collected:
        return (None, False)
    raw = "\n".join(collected)
    m = re.search(r"<sub\b[^>]*>(.*?)</sub>", raw, re.I | re.S)
    inner = m.group(1) if m else raw
    plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
    plain = re.sub(r"\s+", " ", plain)
    return (plain, centered)


def check_captions(md_text: str, name: str) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    clean = _strip_fences(md_text)
    lines = clean.splitlines()
    figures = _find_figures_with_lines(md_text)
    if len(figures) <= 1:
        return issues

    for idx, (s_ln, e_ln, _blk, src) in enumerate(figures[1:], start=2):
        cap, centered = _extract_caption_after(lines, e_ln)
        label = src or f"figure #{idx}"
        if cap is None:
            issues.append(("WARN", f"[{name}:{s_ln + 1}] Figure ({label}) is missing a <sub> caption."))
            continue
        units = width_units(cap)
        if units > 64.0:
            issues.append(
                ("WARN", f"[{name}:{s_ln + 1}] Caption for {label} is {units:.1f} width units (> 64; wraps past 2 lines).")
            )
        enum_count = cap.count("、") + cap.count("，") + cap.count(",")
        if enum_count > 4:
            issues.append(
                ("WARN", f"[{name}:{s_ln + 1}] Feature-list caption ({enum_count} separators > 4) for {label}.")
            )
        if centered:
            issues.append(
                ("WARN", f"[{name}:{s_ln + 1}] Centered caption for {label}; left-align captions.")
            )
    return issues


def check_centering(md_text: str, name: str) -> list[tuple[str, str]]:
    clean = _strip_fences(md_text)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", clean) if b.strip()]
    if not blocks:
        return []
    centered = sum(1 for b in blocks if CENTER_TAG_RE.search(b))
    ratio = centered / len(blocks)
    if ratio > 0.40:
        return [("WARN", f"[{name}] {centered}/{len(blocks)} ({ratio:.0%}) blocks are centered (> 40%). Prefer left-aligned Swiss rhythm.")]
    return []


def check_alt(md_text: str, name: str) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    clean = _strip_fences(md_text)
    for m in IMG_ASSET_RE.finditer(clean):
        attrs = m.group(1) + " " + m.group(3)
        src = m.group(2)
        alt_m = re.search(r'\balt\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', attrs, re.I)
        alt = (alt_m.group(1) if alt_m.group(1) is not None else alt_m.group(2)) if alt_m else ""
        alt = html.unescape(alt).strip()
        if not alt:
            issues.append(("ERROR", f"[{name}] <img> for {src} is missing alt text."))
            continue
        stem = Path(src).stem
        if alt.lower() == stem.lower() or GENERIC_ALT_RE.match(alt):
            issues.append(("WARN", f"[{name}] Generic alt text '{alt}' for {src}. Describe the visual relationship."))
            continue
        u = width_units(alt)
        if u < 10.0 or u > 100.0:
            issues.append(("WARN", f"[{name}] Alt text for {src} is {u:.1f} width units (recommended 10-100)."))
    return issues


def _asset_aspect_bucket(root: Path, src: str) -> str:
    if not src:
        return "unknown"
    p = (root / src).resolve()
    if not p.exists():
        return "unknown"
    ratio: float | None = None
    if p.suffix.lower() == ".png":
        try:
            with Image.open(p) as im:
                if im.height > 0:
                    ratio = im.width / im.height
        except Exception:
            ratio = None
    elif p.suffix.lower() == ".svg":
        try:
            vb = _svg_viewbox_size(ET.fromstring(p.read_text(encoding="utf-8")))
            if vb and vb[1] > 0:
                ratio = vb[0] / vb[1]
        except Exception:
            ratio = None
    if ratio is None:
        return "unknown"
    if ratio < 1.6:
        return "<1.6"
    if ratio <= 2.6:
        return "1.6-2.6"
    return ">2.6"


def section_signatures(root: Path, md_text: str) -> list[tuple]:
    """Compute structural signatures for sections split on h1/h2 headings."""
    lines = md_text.splitlines()
    sec_starts: list[int] = []
    in_fence = False
    for idx, ln in enumerate(lines):
        st = ln.strip()
        if st.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^(#{1,2}\s|<h[12]\b|<a\s+id=)", st, re.I):
            sec_starts.append(idx)

    if not sec_starts:
        return []
    sec_starts.append(len(lines))

    sigs: list[tuple] = []
    for a, b in zip(sec_starts, sec_starts[1:]):
        chunk = "\n".join(lines[a:b])
        figs = _find_figures_with_lines(chunk)
        if not figs:
            continue
        first_src = figs[0][3]
        aspect = _asset_aspect_bucket(root, first_src)
        has_code = "```" in chunk
        has_table = bool(re.search(r"^\s*\|.*\|\s*$", chunk, re.M) or "<table" in chunk.lower())
        has_tree = "├──" in chunk or "└──" in chunk
        cap, _ = _extract_caption_after(_strip_fences(chunk).splitlines(), figs[0][1])
        if cap is None:
            cap_bucket = "none"
        elif width_units(cap) <= 32.0:
            cap_bucket = "<=32"
        else:
            cap_bucket = ">32"
        sigs.append((len(figs), aspect, has_code, has_table, has_tree, cap_bucket))
    return sigs


def check_repetition(root: Path, md_text: str, name: str) -> list[tuple[str, str]]:
    sigs = section_signatures(root, md_text)
    if len(sigs) < 3:
        return []
    run = 1
    for prev, cur in zip(sigs, sigs[1:]):
        if cur == prev:
            run += 1
            if run >= 3:
                return [("WARN", f"[{name}] Visual skeleton fatigue: {run} consecutive figure sections share signature {cur}.")]
        else:
            run = 1
    return []


def _dhash64(png_path: Path) -> int:
    with Image.open(png_path) as im:
        gray = im.convert("L").resize((9, 8), Image.Resampling.BILINEAR)
        px = list(gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata())
    bits = 0
    for y in range(8):
        row_off = y * 9
        for x in range(8):
            if px[row_off + x] < px[row_off + x + 1]:
                bits |= 1 << (y * 8 + x)
    return bits


def check_dhash(root: Path, md_text: str, name: str) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    clean = _strip_fences(md_text)
    pngs: list[Path] = []
    for m in IMG_ASSET_RE.finditer(clean):
        src = m.group(2)
        if src.lower().endswith(".png") and not Path(src).stem.endswith("-light"):
            p = (root / src).resolve()
            if p.exists() and (not pngs or pngs[-1] != p):
                pngs.append(p)
    if len(pngs) < 2:
        return issues

    hashes = [(p, _dhash64(p)) for p in pngs]
    for (p1, h1), (p2, h2) in zip(hashes, hashes[1:]):
        dist = (h1 ^ h2).bit_count()
        if dist < 10:
            issues.append(
                ("WARN", f"[{name}] Consecutive PNGs {p1.name} and {p2.name} look structurally similar (dHash distance {dist} < 10).")
            )
    return issues


def check_table_bloat(md_text: str, name: str, max_units: float = 36.0) -> list[tuple[str, str]]:
    """Warn on bloated prose cells in Markdown tables that crush into vertical sausages on mobile."""
    issues: list[tuple[str, str]] = []
    clean = _strip_fences(md_text)
    for lineno, line in enumerate(clean.splitlines(), start=1):
        st = line.strip()
        if not (st.startswith("|") and st.endswith("|")):
            continue
        cells = [c.strip() for c in st.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        for cell in cells:
            visible = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)
            visible = html.unescape(re.sub(r"<[^>]+>", "", visible))
            visible = re.sub(r"[`*_~]", "", visible).strip()
            u = width_units(visible)
            if u > max_units:
                snippet = visible[:24] + ("…" if len(visible) > 24 else "")
                issues.append((
                    "WARN",
                    f"[{name}:{lineno}] Bloated table cell ({u:.1f} > {max_units:g} width units): '{snippet}'. "
                    "Shorten to scannable phrases or use a borderless editorial index list.",
                ))
                break
    return issues
