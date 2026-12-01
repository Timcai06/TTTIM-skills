#!/usr/bin/env python3
"""Headless Chromium geometry, SVG polarity, 390px reflow, and ink-rhythm QA checks."""
from __future__ import annotations

import html
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "chromium",
    "chromium-browser",
]


def find_chrome() -> str | None:
    for candidate in CHROME_CANDIDATES:
        p = Path(candidate)
        if p.is_absolute() and p.exists():
            return str(p)
        found = shutil.which(candidate)
        if found:
            return found
    return None


def polarity_issue(im: Image.Image, is_light: bool, name: str) -> tuple[str, str] | None:
    """Detect glaring white bricks on dark assets or heavy pitch-black blocks on light assets."""
    rgba = im.convert("RGBA").resize((360, 260), Image.Resampling.BILINEAR)
    pixels = list(rgba.get_flattened_data() if hasattr(rgba, "get_flattened_data") else rgba.getdata())
    total = len(pixels)
    if not is_light:
        bright_white = sum(1 for r, g, b, a in pixels if a > 200 and r > 232 and g > 232 and b > 232)
        ratio = bright_white / total
        if ratio > 0.12:
            return (
                "ERROR",
                f"[{name}] Dark-mode asset contains {ratio:.1%} bright white pixels (>12% limit) — "
                "causes glaring white patches on dark GitHub pages.",
            )
    else:
        pitch_black = sum(1 for r, g, b, a in pixels if a > 200 and r < 24 and g < 24 and b < 24)
        ratio = pitch_black / total
        if ratio > 0.14:
            return (
                "ERROR",
                f"[{name}] Light-mode asset contains {ratio:.1%} pitch-black pixels (>14% limit) — "
                "causes heavy black bricks on light GitHub pages.",
            )
    return None


def dump_dom_json(chrome: str, html_path: Path, width: int, height: int = 1200) -> dict:
    """Run headless Chrome --dump-dom and parse JSON from <pre id='qa-result'>."""
    with tempfile.TemporaryDirectory(prefix="ttt_dom_") as prof_dir:
        proc = subprocess.run(
            [
                chrome,
                "--headless=new",
                f"--user-data-dir={prof_dir}",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                f"--window-size={width},{height}",
                "--virtual-time-budget=5000",
                "--dump-dom",
                html_path.as_uri(),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
    m = re.search(r'<pre\s+id="qa-result"[^>]*>(.*?)</pre>', proc.stdout, re.S | re.I)
    if not m:
        raise RuntimeError(f"qa-result element missing from dump-dom output for {html_path.name}")
    raw = html.unescape(m.group(1)).strip()
    if not raw:
        raise RuntimeError(f"qa-result element empty in dump-dom output for {html_path.name}")
    return json.loads(raw)


def _prefix_svg_ids(svg_markup: str, prefix: str) -> str:
    cleaned = re.sub(r"<\?xml[^>]*\?>", "", svg_markup).strip()
    cleaned = re.sub(r"<!DOCTYPE[^>]*>", "", cleaned, flags=re.I).strip()
    cleaned = re.sub(r'\bid="([^"]+)"', rf'id="{prefix}-\1"', cleaned)
    cleaned = re.sub(r"url\(#([^)]+)\)", rf"url(#{prefix}-\1)", cleaned)
    cleaned = re.sub(r'\b((?:xlink:)?href)="#([^"]+)"', rf'\1="#{prefix}-\2"', cleaned)
    return cleaned


def _svg_vb_dims(svg_path: Path) -> tuple[float, float]:
    try:
        root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
        vb = root.get("viewBox", "").replace(",", " ").split()
        if len(vb) == 4:
            return (max(1.0, float(vb[2])), max(1.0, float(vb[3])))
        w = float(root.get("width", "840").rstrip("px"))
        h = float(root.get("height", "240").rstrip("px"))
        return (max(1.0, w), max(1.0, h))
    except Exception:
        return (840.0, 240.0)


def check_svg_geometry(svg_paths: list[Path], chrome: str | None = None) -> list[tuple[str, str]]:
    if not svg_paths:
        return []
    chrome = chrome or find_chrome()
    if not chrome:
        return [("WARN", "Chrome not found; skipped SVG geometry checks.")]

    blocks: list[str] = []
    for idx, p in enumerate(svg_paths):
        markup = _prefix_svg_ids(p.read_text(encoding="utf-8"), f"f{idx}")
        vb_w, vb_h = _svg_vb_dims(p)
        blocks.append(
            f'<div class="svg-wrap" data-file="{html.escape(p.name)}" '
            f'style="width:{vb_w:.1f}px;height:{vb_h:.1f}px">{markup}</div>'
        )

    js = r"""
document.fonts.ready.then(() => {
  const out = [];
  for (const wrap of document.querySelectorAll('.svg-wrap')) {
    const file = wrap.dataset.file;
    const svg = wrap.querySelector('svg');
    if (!svg) continue;
    const sr = svg.getBoundingClientRect();
    if (sr.width <= 0 || sr.height <= 0) continue;
    const vb = svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width
      ? svg.viewBox.baseVal
      : { x: 0, y: 0, width: sr.width, height: sr.height };
    const sx = vb.width / sr.width;
    const sy = vb.height / sr.height;

    const toVb = (r) => ({
      x: vb.x + (r.left - sr.left) * sx,
      y: vb.y + (r.top - sr.top) * sy,
      w: r.width * sx,
      h: r.height * sy,
    });

    const boxMap = new Map();
    for (const b of svg.querySelectorAll('[data-box]')) {
      boxMap.set(b.getAttribute('data-box'), toVb(b.getBoundingClientRect()));
    }

    const texts = [];
    for (const el of svg.querySelectorAll('text')) {
      const cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
      if (!(el.textContent || '').trim()) continue;
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) continue;
      const box = toVb(r);
      const label = (el.textContent || '').trim().slice(0, 32);
      texts.push({ el, box, label });

      if (
        box.x < vb.x - 1 ||
        box.y < vb.y - 1 ||
        box.x + box.w > vb.x + vb.width + 1 ||
        box.y + box.h > vb.y + vb.height + 1
      ) {
        out.push(['ERROR', `[${file}] Text "${label}" clipped outside viewBox.`]);
      }

      const targetId = el.getAttribute('data-in');
      if (targetId && boxMap.has(targetId)) {
        const nb = boxMap.get(targetId);
        if (
          box.x < nb.x - 1 ||
          box.y < nb.y - 1 ||
          box.x + box.w > nb.x + nb.width + 1 ||
          box.y + box.h > nb.y + nb.height + 1
        ) {
          out.push(['ERROR', `[${file}] Text "${label}" overflows its node "${targetId}".`]);
        }
      }

      const predRaw = el.getAttribute('data-w');
      if (predRaw) {
        const pred = parseFloat(predRaw);
        const actual = el.getComputedTextLength();
        if (pred > 0 && Math.abs(actual - pred) / pred > 0.04) {
          const pct = ((actual - pred) / pred * 100).toFixed(1);
          out.push(['WARN', `[${file}] Text "${label}" width mismatch (${actual.toFixed(1)} vs ${pred.toFixed(1)}, ${pct}%) — possible font fallback.`]);
        }
      }
    }

    for (let i = 0; i < texts.length; i++) {
      for (let j = i + 1; j < texts.length; j++) {
        const A = texts[i], B = texts[j];
        if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
        const ax1 = A.box.x + 1, ay1 = A.box.y + 1, ax2 = A.box.x + A.box.w - 1, ay2 = A.box.y + A.box.h - 1;
        const bx1 = B.box.x + 1, by1 = B.box.y + 1, bx2 = B.box.x + B.box.w - 1, by2 = B.box.y + B.box.h - 1;
        if (ax2 <= ax1 || ay2 <= ay1 || bx2 <= bx1 || by2 <= by1) continue;
        const iw = Math.min(ax2, bx2) - Math.max(ax1, bx1);
        const ih = Math.min(ay2, by2) - Math.max(ay1, by1);
        if (iw > 0 && ih > 0 && iw * ih > 4) {
          out.push(['ERROR', `[${file}] Text "${A.label}" overlaps "${B.label}" (area=${(iw * ih).toFixed(1)}).`]);
        }
      }
    }
  }
  document.getElementById('qa-result').textContent = JSON.stringify({ issues: out });
});
"""
    page_html = f"""<!doctype html><html><head><meta charset="utf-8"></head>
<body style="margin:0;padding:16px;background:#0d1117;">
{''.join(blocks)}
<pre id="qa-result"></pre>
<script>{js}</script>
</body></html>"""

    with tempfile.TemporaryDirectory(prefix="ttt_svg_geom_") as tmp_s:
        tmp = Path(tmp_s)
        hfile = tmp / "geom.html"
        hfile.write_text(page_html, encoding="utf-8")
        data = dump_dom_json(chrome, hfile, width=1024, height=2000)
    return [(lvl, msg) for lvl, msg in data.get("issues", [])]


def rasterize_svg_polarity(svg_paths: list[Path], chrome: str | None = None) -> list[tuple[str, str]]:
    if not svg_paths:
        return []
    chrome = chrome or find_chrome()
    if not chrome:
        return [("WARN", "Chrome not found; skipped SVG polarity check.")]

    issues: list[tuple[str, str]] = []
    with tempfile.TemporaryDirectory(prefix="ttt_svg_pol_") as tmp_s:
        tmp = Path(tmp_s)
        for idx, svg in enumerate(svg_paths):
            vb_w, vb_h = _svg_vb_dims(svg)
            win_w = 840
            win_h = max(120, math.ceil(win_w * vb_h / vb_w))
            hfile = tmp / f"pol_{idx}.html"
            png_out = tmp / f"pol_{idx}.png"
            prof = tmp / f"prof_{idx}"
            prof.mkdir()
            hfile.write_text(
                f'<!doctype html><html><body style="margin:0;background:transparent">'
                f'<img src="{svg.resolve().as_uri()}" style="width:{win_w}px;height:{win_h}px;display:block">'
                f"</body></html>",
                encoding="utf-8",
            )
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    f"--user-data-dir={prof}",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    "--default-background-color=00000000",
                    "--force-device-scale-factor=1",
                    f"--window-size={win_w},{win_h}",
                    f"--screenshot={png_out}",
                    hfile.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            with Image.open(png_out) as im:
                issue = polarity_issue(im, svg.name.endswith("-light.svg"), svg.name)
                if issue:
                    issues.append(issue)
    return issues


def check_reflow(
    out_dir: Path | None,
    tag: str,
    page_html_base: str,
    chrome: str | None = None,
) -> tuple[list[tuple[str, str]], Path | None]:
    chrome = chrome or find_chrome()
    if not chrome:
        return ([("WARN", "Chrome not found; skipped 390px reflow check.")], None)

    probe_js = r"""
<pre id="qa-result" style="display:none"></pre>
<script>
(() => {
  const tables = [];
  for (const t of document.querySelectorAll('table')) {
    if (t.scrollWidth > t.clientWidth + 1) {
      tables.push({ sw: t.scrollWidth, cw: t.clientWidth });
    }
  }
  const pres = [];
  for (const p of document.querySelectorAll('pre')) {
    if (p.scrollWidth > p.clientWidth + 1) {
      pres.push({ sw: p.scrollWidth, cw: p.clientWidth, text: (p.innerText || '').trim().slice(0, 40) });
    }
  }
  const navWraps = [];
  for (const p of document.querySelectorAll('p')) {
    if (p.querySelectorAll('kbd').length >= 3) {
      const lh = parseFloat(getComputedStyle(p).lineHeight) || 24;
      const h = p.getBoundingClientRect().height;
      if (h > 2.6 * lh) {
        navWraps.push({ h: Math.round(h), lh: Math.round(lh) });
      }
    }
  }
  document.getElementById('qa-result').textContent = JSON.stringify({
    scrollHeight: document.documentElement.scrollHeight,
    tables,
    pres,
    navWraps,
  });
})();
</script>"""
    probe_html = page_html_base.replace("</body>", f"{probe_js}</body>")
    issues: list[tuple[str, str]] = []
    out_png: Path | None = None

    with tempfile.TemporaryDirectory(prefix="ttt_reflow_") as tmp_s:
        tmp = Path(tmp_s)
        hfile = tmp / f"reflow_{tag}.html"
        hfile.write_text(probe_html, encoding="utf-8")
        data = dump_dom_json(chrome, hfile, width=390, height=1200)
        for t in data.get("tables", []):
            issues.append(
                ("WARN", f"[page_{tag}_390] Table overflows 358px mobile column ({t['sw']} > {t['cw']}px).")
            )
        for p in data.get("pres", []):
            issues.append(
                ("WARN", f"[page_{tag}_390] Code block overflows mobile width ({p['sw']} > {p['cw']}px): {p['text']!r}.")
            )
        for nv in data.get("navWraps", []):
            issues.append(
                ("WARN", f"[page_{tag}_390] <kbd> nav wraps to 3+ lines at 390px (height {nv['h']}px, lh {nv['lh']}px).")
            )

        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            shot_h = max(600, int(data.get("scrollHeight", 1600)) + 40)
            shot_html = tmp / f"shot_{tag}_390.html"
            shot_html.write_text(page_html_base, encoding="utf-8")
            prof = tmp / f"prof_{tag}"
            prof.mkdir()
            raw_png = tmp / f"raw_{tag}_390.png"
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    f"--user-data-dir={prof}",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    f"--window-size=390,{shot_h}",
                    "--force-device-scale-factor=3",
                    f"--screenshot={raw_png}",
                    shot_html.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            target = out_dir / f"page_{tag}_390.png"
            with Image.open(raw_png) as im:
                im.convert("RGB").save(target, optimize=True)
            out_png = target

    return (issues, out_png)


def ink_profile_checks(png_880_path: Path, bg_rgb: tuple[int, int, int], tag: str) -> list[tuple[str, str]]:
    """Detect long dense text walls and excessive blank dead zones from an 880px page render."""
    issues: list[tuple[str, str]] = []
    with Image.open(png_880_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        dw = 236
        dh = max(1, round(h * dw / w))
        small = rgb.resize((dw, dh), Image.Resampling.BILINEAR)
        px = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())

    row_ink: list[float] = []
    br, bg, bb = bg_rgb
    for y in range(dh):
        off = y * dw
        ink_cnt = 0
        for x in range(dw):
            r, g, b = px[off + x]
            if max(abs(r - br), abs(g - bg), abs(b - bb)) > 24:
                ink_cnt += 1
        row_ink.append(ink_cnt / dw)

    n = len(row_ink)
    smooth: list[float] = []
    for i in range(n):
        lo = max(0, i - 5)
        hi = min(n, i + 7)
        smooth.append(sum(row_ink[lo:hi]) / (hi - lo))

    px_per_row = h / dh
    viewport_rows = 200  # 800 CSS px at 4px/row

    # Wall: smoothed > 0.22 continuously for > 1.2 viewport
    wall_limit = int(1.2 * viewport_rows)
    run_start: int | None = None
    for i, val in enumerate(smooth):
        if val > 0.22:
            if run_start is None:
                run_start = i
        else:
            if run_start is not None and (i - run_start) > wall_limit:
                y0, y1 = run_start * px_per_row, i * px_per_row
                avg_ink = sum(smooth[run_start:i]) / (i - run_start)
                issues.append(
                    ("WARN", f"[page_{tag}_880] Dense wall of content from y={y0:.0f}px to {y1:.0f}px (avg ink {avg_ink:.2f} > 0.22 for {(i - run_start) / viewport_rows:.1f} screens).")
                )
            run_start = None
    if run_start is not None and (n - run_start) > wall_limit:
        y0, y1 = run_start * px_per_row, n * px_per_row
        avg_ink = sum(smooth[run_start:n]) / (n - run_start)
        issues.append(
            ("WARN", f"[page_{tag}_880] Dense wall of content from y={y0:.0f}px to {y1:.0f}px (avg ink {avg_ink:.2f} > 0.22 for {(n - run_start) / viewport_rows:.1f} screens).")
        )

    # Dead zone: raw_ink < 0.002 for > 0.6 viewport, excluding bottom 64px
    dead_limit = int(0.6 * viewport_rows)
    end_limit = max(0, n - math.ceil(64.0 / px_per_row))
    first_ink = next((i for i, v in enumerate(row_ink) if v >= 0.002), 0)
    d_start: int | None = None
    for i in range(first_ink, end_limit):
        if row_ink[i] < 0.002:
            if d_start is None:
                d_start = i
        else:
            if d_start is not None and (i - d_start) > dead_limit:
                y0, y1 = d_start * px_per_row, i * px_per_row
                issues.append(
                    ("WARN", f"[page_{tag}_880] Blank dead zone from y={y0:.0f}px to {y1:.0f}px ({(i - d_start) / viewport_rows:.1f} screens > 0.6).")
                )
            d_start = None
    if d_start is not None and (end_limit - d_start) > dead_limit:
        y0, y1 = d_start * px_per_row, end_limit * px_per_row
        issues.append(
            ("WARN", f"[page_{tag}_880] Blank dead zone from y={y0:.0f}px to {y1:.0f}px ({(end_limit - d_start) / viewport_rows:.1f} screens > 0.6).")
        )

    return issues


def first_code_block_check(top_px: float | None, tag: str) -> list[tuple[str, str]]:
    if top_px is not None and top_px > 2000.0:
        return [("WARN", f"[page_{tag}_880] First code block starts at y={top_px:.0f}px (> 2000px).")]
    return []
