#!/usr/bin/env python3
"""Subset and embed bundled SIL OFL fonts into SVGs, and compute monospace/CJK text widths."""
from __future__ import annotations

import base64
import hashlib
import shutil
import subprocess
import tempfile
import unicodedata
from io import BytesIO
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"
DM_MONO_TTF = FONTS_DIR / "DMMono-Regular.ttf"
BIG_SHOULDERS_TTF = FONTS_DIR / "BigShoulders-Bold.ttf"
CRIMSON_ITALIC_TTF = FONTS_DIR / "CrimsonPro-Italic.ttf"

_CACHE: dict[tuple[str, str, str], str] = {}


def is_cjk_char(ch: str) -> bool:
    if ord(ch) >= 0x2E80:
        return True
    return unicodedata.east_asian_width(ch) in ("F", "W")


def text_width(s: str, size: float) -> float:
    """DM Mono has uniform 0.6em advance; CJK/full-width chars are 1.0em."""
    units = sum(1.0 if is_cjk_char(ch) else 0.6 for ch in s)
    return units * size


def _normalize_subset_chars(chars: str) -> str:
    keep = set(" 0123456789")
    for ch in chars:
        if ord(ch) < 0x2E80 and not is_cjk_char(ch) and (ch == " " or ch.isprintable()):
            keep.add(ch)
    return "".join(sorted(keep))


def _subset_inprocess(ttf_path: Path, text: str) -> bytes | None:
    try:
        from fontTools.subset import Options, Subsetter, load_font, save_font  # type: ignore
        import brotli  # type: ignore  # noqa: F401
    except Exception:
        return None
    try:
        opts = Options()
        opts.flavor = "woff2"
        font = load_font(str(ttf_path), opts)
        subsetter = Subsetter(opts)
        subsetter.populate(text=text)
        subsetter.subset(font)
        buf = BytesIO()
        save_font(font, buf, opts)
        return buf.getvalue()
    except Exception:
        return None


def _subset_via_uv(ttf_path: Path, text: str) -> bytes | None:
    uv = shutil.which("uv")
    if not uv:
        return None
    try:
        with tempfile.TemporaryDirectory(prefix="ttt_subset_") as tmp_s:
            tmp = Path(tmp_s)
            txt_f = tmp / "chars.txt"
            out_f = tmp / "out.woff2"
            txt_f.write_text(text, encoding="utf-8")
            subprocess.run(
                [
                    uv,
                    "run",
                    "--offline",
                    "--with",
                    "fonttools",
                    "--with",
                    "brotli",
                    "python",
                    "-m",
                    "fontTools.subset",
                    str(ttf_path),
                    f"--text-file={txt_f}",
                    "--flavor=woff2",
                    f"--output-file={out_f}",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=25,
            )
            if out_f.exists() and out_f.stat().st_size > 0:
                return out_f.read_bytes()
    except Exception:
        return None
    return None


def embed_font(
    ttf_path: Path,
    chars: str,
    family: str,
    weight: int = 400,
    style: str = "normal",
) -> str:
    """Return @font-face CSS embedding a subsetted WOFF2 (or full TTF fallback) for any bundled font."""
    norm = _normalize_subset_chars(chars)
    digest = hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]
    key = (ttf_path.name, family, digest)
    if key in _CACHE:
        return _CACHE[key]

    data = _subset_inprocess(ttf_path, norm)
    if data is None:
        data = _subset_via_uv(ttf_path, norm)

    if data is not None:
        b64 = base64.b64encode(data).decode("ascii")
        css = (
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    else:
        b64 = base64.b64encode(ttf_path.read_bytes()).decode("ascii")
        css = (
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
        )
    _CACHE[key] = css
    return css


def embed_css(chars: str, family: str = "TTTMono") -> str:
    """Return @font-face CSS embedding a subsetted WOFF2 of DM Mono."""
    return embed_font(DM_MONO_TTF, chars, family=family, weight=400, style="normal")
