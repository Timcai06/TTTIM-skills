#!/usr/bin/env python3
"""Capture real command PTY output and render transparent dual-theme animated SVG terminal replays."""
from __future__ import annotations

import argparse
import fcntl
import math
import os
import pty
import re
import select
import shlex
import signal
import struct
import sys
import termios
import time
from dataclasses import dataclass
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance  # noqa: E402
import svgfont  # noqa: E402

HOME_STR = str(Path.home())
TOKEN_RE = re.compile(r"(ghp_|github_pat_|gho_|sk-|xox[abp]-)[A-Za-z0-9_\-]{10,}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

# 16 ANSI colors tuned for APCA |Lc| >= 45 on dark (#0d1117 / #22272e) and light (#ffffff)
ANSI_DARK = [
    "#9da7b3", "#ff7b72", "#56d364", "#e3b341",
    "#79c0ff", "#d2a8ff", "#56d4dd", "#d0d7de",
    "#a5aeb8", "#ffa198", "#7ee787", "#f2cc60",
    "#a5d6ff", "#e2c5ff", "#76e3ea", "#f0f6fc",
]
ANSI_LIGHT = [
    "#24292f", "#cf222e", "#116329", "#7a5200",
    "#0969da", "#8250df", "#0b6e75", "#57606a",
    "#424a53", "#a40e26", "#1a7f37", "#633c01",
    "#0550ae", "#6639ba", "#055c63", "#1f2328",
]

PALETTE_DARK = {"fg": "#e6edf3", "muted": "#9da7b3", "accent": "#e0a96d", "ansi": ANSI_DARK}
PALETTE_LIGHT = {"fg": "#1f2328", "muted": "#57606a", "accent": "#9a6700", "ansi": ANSI_LIGHT}

# Standard 16 RGB points for 256-color mapping
CUBE_LEVELS = (0, 95, 135, 175, 215, 255)
ANSI_RGB = [
    (0, 0, 0), (170, 0, 0), (0, 170, 0), (170, 85, 0),
    (0, 0, 170), (170, 0, 170), (0, 170, 170), (170, 170, 170),
    (85, 85, 85), (255, 85, 85), (85, 255, 85), (255, 255, 85),
    (85, 85, 255), (255, 85, 255), (85, 255, 255), (255, 255, 255),
]


def _nearest_ansi16(r: int, g: int, b: int) -> int:
    best_i = 7
    best_d = 10**9
    for idx, (ar, ag, ab) in enumerate(ANSI_RGB):
        d = (r - ar) ** 2 + (g - ag) ** 2 + (b - ab) ** 2
        if d < best_d:
            best_d = d
            best_i = idx
    return best_i


def _xterm256_to_16(n: int) -> int:
    if n < 16:
        return max(0, n)
    if n < 232:
        n -= 16
        r = CUBE_LEVELS[n // 36]
        g = CUBE_LEVELS[(n // 6) % 6]
        b = CUBE_LEVELS[n % 6]
        return _nearest_ansi16(r, g, b)
    gray = 8 + (n - 232) * 10
    if gray < 64:
        return 0
    if gray < 140:
        return 8
    if gray < 205:
        return 7
    return 15


def redact_text(s: str) -> str:
    if HOME_STR and len(HOME_STR) > 1:
        s = s.replace(HOME_STR, "~")
    s = TOKEN_RE.sub("‹redacted›", s)
    s = EMAIL_RE.sub("‹email›", s)
    return s


@dataclass(frozen=True)
class Cell:
    ch: str = " "
    fg: int | str | None = None  # int 0..15, "muted", "accent", "#rrggbb", or None
    bold: bool = False
    dim: bool = False
    italic: bool = False
    wide_cont: bool = False


class TerminalEmulator:
    """Minimal ANSI/VT terminal grid for PTY output capture."""

    def __init__(self, cols: int, rows: int) -> None:
        self.cols = cols
        self.rows = rows
        self.history: list[list[Cell]] = []
        self.screen: list[list[Cell]] = [self._blank_row() for _ in range(rows)]
        self.r = 0
        self.c = 0
        self.fg: int | str | None = None
        self.bold = False
        self.dim = False
        self.italic = False
        self._buf = ""

    def _blank_row(self) -> list[Cell]:
        return [Cell() for _ in range(self.cols)]

    def _newline(self) -> None:
        self.r += 1
        if self.r >= self.rows:
            self.history.append(self.screen.pop(0))
            self.screen.append(self._blank_row())
            self.r = self.rows - 1

    def _put_char(self, ch: str) -> None:
        w = 2 if svgfont.is_cjk_char(ch) else 1
        if self.c + w > self.cols:
            self.c = 0
            self._newline()
        self.screen[self.r][self.c] = Cell(
            ch=ch, fg=self.fg, bold=self.bold, dim=self.dim, italic=self.italic
        )
        self.c += 1
        if w == 2 and self.c < self.cols:
            self.screen[self.r][self.c] = Cell(
                ch="", fg=self.fg, bold=self.bold, dim=self.dim, italic=self.italic, wide_cont=True
            )
            self.c += 1

    def _apply_sgr(self, params: list[int]) -> None:
        if not params:
            params = [0]
        i = 0
        while i < len(params):
            p = params[i]
            if p == 0:
                self.fg = None
                self.bold = False
                self.dim = False
                self.italic = False
            elif p == 1:
                self.bold = True
            elif p == 2:
                self.dim = True
            elif p == 3:
                self.italic = True
            elif p == 22:
                self.bold = False
                self.dim = False
            elif p == 23:
                self.italic = False
            elif 30 <= p <= 37:
                self.fg = p - 30
            elif p == 39:
                self.fg = None
            elif 90 <= p <= 97:
                self.fg = p - 90 + 8
            elif p in (38, 48):
                is_fg = p == 38
                if i + 1 < len(params):
                    mode = params[i + 1]
                    if mode == 5 and i + 2 < len(params):
                        if is_fg:
                            self.fg = _xterm256_to_16(params[i + 2])
                        i += 2
                    elif mode == 2 and i + 4 < len(params):
                        if is_fg:
                            r, g, b = params[i + 2], params[i + 3], params[i + 4]
                            r = max(0, min(255, r))
                            g = max(0, min(255, g))
                            b = max(0, min(255, b))
                            self.fg = f"#{r:02x}{g:02x}{b:02x}"
                        i += 4
            i += 1

    def feed(self, text: str) -> None:
        s = self._buf + text
        self._buf = ""
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if ch == "\x1b":
                if i + 1 >= n:
                    self._buf = s[i:]
                    break
                nxt = s[i + 1]
                if nxt == "[":
                    # CSI sequence
                    j = i + 2
                    while j < n and not ("@" <= s[j] <= "~"):
                        j += 1
                    if j >= n:
                        self._buf = s[i:]
                        break
                    raw_params = s[i + 2 : j]
                    cmd = s[j]
                    i = j + 1
                    if raw_params.startswith("?") or raw_params.startswith(">"):
                        continue
                    parts = [int(x) if x.isdigit() else 0 for x in raw_params.split(";")] if raw_params else []
                    if cmd == "m":
                        self._apply_sgr(parts)
                    elif cmd == "K":
                        mode = parts[0] if parts else 0
                        if mode == 0:
                            for k in range(self.c, self.cols):
                                self.screen[self.r][k] = Cell()
                        elif mode == 1:
                            for k in range(0, min(self.c + 1, self.cols)):
                                self.screen[self.r][k] = Cell()
                        elif mode == 2:
                            self.screen[self.r] = self._blank_row()
                    elif cmd == "J":
                        mode = parts[0] if parts else 0
                        if mode == 2:
                            self.screen = [self._blank_row() for _ in range(self.rows)]
                            self.r = 0
                            self.c = 0
                        elif mode == 0:
                            for k in range(self.c, self.cols):
                                self.screen[self.r][k] = Cell()
                            for rr in range(self.r + 1, self.rows):
                                self.screen[rr] = self._blank_row()
                        elif mode == 1:
                            for rr in range(0, self.r):
                                self.screen[rr] = self._blank_row()
                            for k in range(0, min(self.c + 1, self.cols)):
                                self.screen[self.r][k] = Cell()
                    elif cmd == "A":
                        self.r = max(0, self.r - (parts[0] or 1 if parts else 1))
                    elif cmd == "B":
                        self.r = min(self.rows - 1, self.r + (parts[0] or 1 if parts else 1))
                    elif cmd == "C":
                        self.c = min(self.cols - 1, self.c + (parts[0] or 1 if parts else 1))
                    elif cmd == "D":
                        self.c = max(0, self.c - (parts[0] or 1 if parts else 1))
                    elif cmd == "G":
                        col1 = parts[0] if parts and parts[0] > 0 else 1
                        self.c = max(0, min(self.cols - 1, col1 - 1))
                    elif cmd in ("H", "f"):
                        row1 = parts[0] if len(parts) >= 1 and parts[0] > 0 else 1
                        col1 = parts[1] if len(parts) >= 2 and parts[1] > 0 else 1
                        self.r = max(0, min(self.rows - 1, row1 - 1))
                        self.c = max(0, min(self.cols - 1, col1 - 1))
                elif nxt == "]":
                    # OSC until BEL or ST
                    bel = s.find("\x07", i + 2)
                    st = s.find("\x1b\\", i + 2)
                    if bel == -1 and st == -1:
                        self._buf = s[i:]
                        break
                    if bel != -1 and (st == -1 or bel < st):
                        i = bel + 1
                    else:
                        i = st + 2
                else:
                    i += 2
                continue

            if ch == "\r":
                self.c = 0
                i += 1
            elif ch == "\n":
                self._newline()
                i += 1
            elif ch == "\b":
                self.c = max(0, self.c - 1)
                i += 1
            elif ch == "\t":
                nxt_tab = min(self.cols - 1, ((self.c // 8) + 1) * 8)
                self.c = nxt_tab
                i += 1
            elif ord(ch) < 32:
                i += 1
            else:
                self._put_char(ch)
                i += 1

    def visible_rows(self) -> list[list[Cell]]:
        all_rows = self.history + self.screen
        last_non_empty = -1
        for idx, row in enumerate(all_rows):
            if any(cell.ch != " " and not cell.wide_cont for cell in row):
                last_non_empty = idx
        if last_non_empty < 0:
            return []
        trimmed = all_rows[: last_non_empty + 1]
        return trimmed[-self.rows :]


def run_pty(cmd: str, cwd: Path, cols: int, rows: int, timeout: float) -> tuple[list[tuple[float, str]], int, float]:
    pid, master_fd = pty.fork()
    if pid == 0:
        os.chdir(str(cwd))
        env = os.environ.copy()
        env["TERM"] = "xterm-256color"
        env["COLUMNS"] = str(cols)
        env["LINES"] = str(rows)
        env["FORCE_COLOR"] = "1"
        env["CLICOLOR_FORCE"] = "1"
        os.execvpe("/bin/sh", ["/bin/sh", "-c", cmd], env)

    try:
        fcntl.ioctl(master_fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    except OSError:
        pass

    chunks: list[tuple[float, str]] = []
    start = time.monotonic()
    deadline = start + timeout
    timed_out = False

    try:
        while True:
            rem = deadline - time.monotonic()
            if rem <= 0:
                timed_out = True
                break
            rlist, _, _ = select.select([master_fd], [], [], min(rem, 0.25))
            if not rlist:
                continue
            try:
                data = os.read(master_fd, 4096)
            except OSError:
                break
            if not data:
                break
            t = time.monotonic() - start
            text = redact_text(data.decode("utf-8", errors="replace"))
            chunks.append((t, text))
    finally:
        if timed_out:
            try:
                os.killpg(pid, signal.SIGKILL)
            except OSError:
                pass
        try:
            os.close(master_fd)
        except OSError:
            pass

    if timed_out:
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass
        raise TimeoutError(f"Command timed out after {timeout:.0f}s: {cmd}")

    _, status = os.waitpid(pid, 0)
    exit_code = os.waitstatus_to_exitcode(status) if hasattr(os, "waitstatus_to_exitcode") else (status >> 8)
    duration = time.monotonic() - start
    return (chunks, exit_code, duration)


def _make_prompt_row(cmd: str, cols: int) -> list[Cell]:
    prompt_str = redact_text(cmd)
    row = [Cell("$", fg="accent", bold=True), Cell(" ", fg=None)]
    for ch in prompt_str:
        w = 2 if svgfont.is_cjk_char(ch) else 1
        if len(row) + w > cols:
            break
        row.append(Cell(ch, fg=None))
        if w == 2:
            row.append(Cell("", fg=None, wide_cont=True))
    return row


def _make_exit_row(exit_code: int, duration: float, cols: int) -> list[Cell]:
    txt = f"exit {exit_code} · {duration:.2f} s"
    return [Cell(ch, fg="muted") for ch in txt[:cols]]


def build_frames(
    cmd: str,
    chunks: list[tuple[float, str]],
    exit_code: int,
    duration: float,
    cols: int,
    rows: int,
) -> list[tuple[float, list[list[Cell]]]]:
    prompt_row = _make_prompt_row(cmd, cols)
    emu = TerminalEmulator(cols=cols, rows=max(1, rows - 2))

    # Coalesce chunks within 50 ms
    groups: list[tuple[float, str]] = []
    for t, txt in chunks:
        if groups and (t - groups[-1][0]) < 0.05:
            groups[-1] = (groups[-1][0], groups[-1][1] + txt)
        else:
            groups.append((t, txt))

    raw_frames: list[tuple[float, list[list[Cell]]]] = [(0.0, [prompt_row])]
    prev_t = 0.0
    comp_t = 0.25  # brief prompt beat
    for t, txt in groups:
        dt = t - prev_t
        prev_t = t
        comp_t += 0.4 if dt > 1.0 else max(0.05, dt)
        emu.feed(txt)
        vis = emu.visible_rows()
        snap = [prompt_row] + vis
        raw_frames.append((comp_t, snap))

    # Append exit line to final frame
    exit_row = _make_exit_row(exit_code, duration, cols)
    last_vis = emu.visible_rows()
    final_rows = [prompt_row] + last_vis
    if len(final_rows) >= rows:
        final_rows = final_rows[-(rows - 1) :]
    final_rows.append(exit_row)
    raw_frames[-1] = (raw_frames[-1][0], final_rows)

    if len(raw_frames) > 120:
        step = (len(raw_frames) - 1) / 119.0
        kept = [raw_frames[round(i * step)] for i in range(119)]
        kept.append(raw_frames[-1])
        raw_frames = kept

    return raw_frames


def _resolve_fg(fg: int | str | None, pal: dict) -> str:
    if fg is None:
        return pal["fg"]
    if fg == "muted":
        return pal["muted"]
    if fg == "accent":
        return pal["accent"]
    if isinstance(fg, int):
        return pal["ansi"][fg % 16]
    return fg


def _row_to_svg(row: list[Cell], y: float, pal: dict, font_size: float = 15.0) -> str:
    runs: list[tuple[int, str, str, bool, bool, bool]] = []
    col_x = 0
    cur_text: list[str] = []
    cur_start = 0
    cur_style: tuple[str, bool, bool, bool] | None = None

    def _flush() -> None:
        if cur_text and cur_style is not None:
            runs.append((cur_start, "".join(cur_text), *cur_style))

    for cell in row:
        if cell.wide_cont:
            continue
        w = 2 if svgfont.is_cjk_char(cell.ch) else 1
        fg_hex = _resolve_fg(cell.fg, pal)
        style = (fg_hex, cell.bold, cell.dim, cell.italic)
        if cell.ch == " " and cur_style is not None and style == cur_style:
            cur_text.append(" ")
        elif cell.ch == " " and cur_style is None:
            col_x += w
            continue
        else:
            if style != cur_style:
                _flush()
                cur_text = [cell.ch]
                cur_start = col_x
                cur_style = style
            else:
                cur_text.append(cell.ch)
        col_x += w
    _flush()

    if not runs:
        return ""

    tspans: list[str] = []
    for start_col, txt, fg_hex, bold, dim, italic in runs:
        trimmed = txt.rstrip()
        if not trimmed:
            continue
        x = 20.0 + start_col * 9.0
        attrs = [f'x="{x:.1f}"', f'fill="{fg_hex}"']
        if bold:
            attrs.append('font-weight="700"')
        if italic:
            attrs.append('font-style="italic"')
        if dim:
            attrs.append('opacity="0.72"')
        tspans.append(f'<tspan {" ".join(attrs)}>{escape(trimmed)}</tspan>')

    if not tspans:
        return ""
    return (
        f'<text y="{y:.1f}" xml:space="preserve" font-family="\'TTTMono\', ui-monospace, Menlo, monospace" '
        f'font-size="{font_size:g}">{"".join(tspans)}</text>'
    )


def render_cast_svg(
    frames: list[tuple[float, list[list[Cell]]]],
    cols: int,
    pal: dict,
    title: str,
    static_only: bool = False,
) -> str:
    if static_only:
        frames = [(0.0, frames[-1][1])]

    max_rows = max((len(rows) for _, rows in frames), default=1)
    vb_w = round(cols * 0.6 * 15.0 + 40.0, 1)
    vb_h = round(max_rows * 21.0 + 40.0, 1)

    used_chars = "".join(cell.ch for _, rows in frames for row in rows for cell in row if cell.ch)
    font_css = svgfont.embed_css(used_chars)

    groups: list[str] = []
    kf_css: list[str] = []
    total_dur = max(0.5, frames[-1][0] + 2.5)
    animated = len(frames) > 1

    for idx, (t_start, rows) in enumerate(frames):
        is_last = idx == len(frames) - 1
        cls = "f last" if is_last else "f"
        row_svgs = []
        for r_idx, row in enumerate(rows):
            y = 20.0 + 15.0 + r_idx * 21.0
            el = _row_to_svg(row, y, pal)
            if el:
                row_svgs.append("    " + el)
        groups.append(f'  <g class="{cls}" id="f{idx}">\n' + "\n".join(row_svgs) + "\n  </g>")

        if animated:
            p0 = max(0.0, min(99.99, (t_start / total_dur) * 100.0))
            if is_last:
                kf_css.append(
                    f"@keyframes k{idx}{{0%{{visibility:hidden}}{p0:.3f}%{{visibility:visible}}100%{{visibility:visible}}}}"
                )
            else:
                t_end = frames[idx + 1][0]
                p1 = max(p0 + 0.01, min(99.99, (t_end / total_dur) * 100.0))
                if idx == 0:
                    kf_css.append(
                        f"@keyframes k{idx}{{0%{{visibility:visible}}{p1:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
                    )
                else:
                    kf_css.append(
                        f"@keyframes k{idx}{{0%{{visibility:hidden}}{p0:.3f}%{{visibility:visible}}{p1:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
                    )
            kf_css.append(f"#f{idx}{{animation:k{idx} {total_dur:.2f}s steps(1) infinite}}")

    base_css = ".f{visibility:hidden}.f.last{visibility:visible}"
    if animated:
        base_css += (
            "@media (prefers-reduced-motion: reduce){"
            ".f{animation:none!important;visibility:hidden}.f.last{visibility:visible}}"
        )

    style_block = font_css + base_css + "".join(kf_css)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w:g} {vb_h:g}" width="{vb_w:g}" height="{vb_h:g}" role="img">\n'
        f"  <title>{escape(title)}</title>\n"
        f"  <style>{style_block}</style>\n"
        + "\n".join(groups)
        + "\n</svg>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture live PTY terminal replay to transparent dual-theme SVG.")
    parser.add_argument("--cmd", required=True, help="Shell command to execute and record.")
    parser.add_argument("--cwd", type=Path, default=Path("."), help="Working directory for command.")
    parser.add_argument("--out", type=Path, default=Path("/tmp/readme_evidence"), help="Output directory.")
    parser.add_argument("--name", required=True, help="Output file stem (writes <name>-dark.svg and <name>-light.svg).")
    parser.add_argument("--cols", type=int, default=72, help="Terminal columns (default 72).")
    parser.add_argument("--rows", type=int, default=18, help="Terminal rows (default 18).")
    parser.add_argument("--timeout", type=float, default=30.0, help="Command timeout in seconds (default 30).")
    parser.add_argument("--static", action="store_true", help="Also write <name>-static-dark/light.svg with final frame only.")
    parser.add_argument("--repo", type=Path, default=None, help="Repository root for provenance recording.")
    args = parser.parse_args()

    cwd = args.cwd.resolve()
    try:
        chunks, exit_code, duration = run_pty(args.cmd, cwd, args.cols, args.rows, args.timeout)
    except TimeoutError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    frames = build_frames(args.cmd, chunks, exit_code, duration, args.cols, args.rows)
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    title = f"Terminal replay: {redact_text(args.cmd)}"
    written: list[Path] = []
    for suffix, pal in [("dark", PALETTE_DARK), ("light", PALETTE_LIGHT)]:
        p = out_dir / f"{args.name}-{suffix}.svg"
        p.write_text(render_cast_svg(frames, args.cols, pal, title=title, static_only=False), encoding="utf-8")
        written.append(p)
        if args.static:
            sp = out_dir / f"{args.name}-static-{suffix}.svg"
            sp.write_text(render_cast_svg(frames, args.cols, pal, title=title, static_only=True), encoding="utf-8")
            written.append(sp)

    for p in written:
        print(f"Wrote {p}")

    if args.repo:
        repo = args.repo.resolve()
        assets_dir = (repo / "assets" / "readme").resolve()
        in_readme_assets = [p for p in written if assets_dir in p.parents]
        if in_readme_assets:
            provenance.record(
                repo,
                in_readme_assets,
                cmd="cast.py " + " ".join(shlex.quote(a) for a in sys.argv[1:]),
                note=f"PTY capture exit={exit_code} duration={duration:.2f}s",
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
