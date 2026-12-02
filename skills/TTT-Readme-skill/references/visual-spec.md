# Visual Craft, Native Palettes & Toolkit Reference (`TTT-Readme-skill`)

## 1. Native Brand Palette Extraction First

Before reaching for any default color, inspect the target repository (`*.css`, `tailwind.config.*`, `theme.*`, shaders, plot scripts, or brand assets) to extract its **native accent pair**:
- Pick `accent_dark` (for `#0d1117` / `#22272e` surfaces) and `accent_light` (for `#ffffff` surfaces) so both achieve **APCA `|Lc| ≥ 45`** against their respective backgrounds.
- Every optional generator script accepts custom brand overrides directly in its `.toml` / `.json` spec:
  - `masthead.py`, `section_plate.py`, `cartograph.py`: `accent_dark = "#..."` and `accent_light = "#..."` (per-file or per-section in `sections.toml`).
  - `paper_plot.py`: `primary_dark` / `primary_light`, `secondary_dark` / `secondary_light`, `accent_dark` / `accent_light`.
- **Fallback Presets** (when a backend/algorithm repo has no visual brand of its own):
  - `monograph` (warm editorial): `#e0a96d` (dark) / `#9a6700` (light), `#f3f1ec` / `#161614` ink.
  - `paper` (scientific survey, aligned with `sci_plot.py`): `#8fe3c0` mint + `#e8a25c` amber (dark) / `#1d6a4f` pine + `#c26d27` ochre (light).
  - `instrument` (industrial telemetry): `#ff6b2b` (dark) / `#d9480f` (light), `#f0f6fc` / `#111315` ink.

---

## 2. Bespoke Craft Techniques (Encouraged Primary Path)

1. **Custom Dual-Theme SVGs**:
   - Always keep the outer `<svg>` canvas transparent (`rgba(0,0,0,0)` — never place an opaque edge-to-edge `<rect>` at `(0,0)` unless setting `data-card="true"` for an intentional framed plate).
   - Import `scripts/svgfont.py` (`embed_font` / `embed_css`) when authoring custom SVGs from Python so embedded WOFF2 subsets (`DM Mono`, `Big Shoulders`, `Crimson Pro Italic`) render with zero platform font drift and pass `qa_geometry.py` bounding-box checks.
   - Keep mobile effective font size readable: `s_eff = font_size × 358 / viewBox_width ≥ 6.5px` (hard error floor `5.5px`; e.g., `≥ 14px` in a `760px` viewBox).
2. **High-Craft Browser Compositions (`scripts/browser_stage.py`)**:
   - `capture_transparent_html(html, out_png, css_width, css_height, scale=2)` renders arbitrary HTML/CSS/SVG layouts via headless Chromium onto a transparent `@2x` RGBA canvas — ideal for overlapping UI spreads, annotated callout loupes, split code-and-preview cards, or custom typographic hero pieces.
   - When showcasing dark-only product UIs on `-light.png`, frame the screenshot inside a crisp archival light card border (`#edf2f5` / `1px` border + soft shadow + gentle gamma lift) so light-mode polarity stays balanced (`≤ 14%` pitch-black pixels).
3. **Local Conda / Matplotlib Scientific Figures**:
   - Reuse the repo's real scientific Python environment (`matplotlib`, `scipy`, `numpy`) for `2×2` composite surveys, topographic contours, ridgeline KDEs, or training curves.
   - Export paired `<stem>-dark.png` and `<stem>-light.png` (or `.svg`) with `fig.patch.set_alpha(0.0)`, `ax.patch.set_alpha(0.0)`, `savefig(..., transparent=True, dpi=300)`, top/right spines hidden, and provenance recorded via `provenance.py record --input <script> --input <data>`.

---

## 3. Optional Accelerator Scripts (Use Only When Helpful)

| Script | Purpose | When to Use / When to Skip |
| :--- | :--- | :--- |
| `scripts/probe.py` & `deps.py` | Repo manifest & AST import graph probe | Fast recon in Phase 1; use `--spec` if a strata/bus diagram fits |
| `scripts/masthead.py` | Editorial/paper/instrument SVG masthead | Great for research/monograph repos; **skip** when a live product stage or minimal header is stronger |
| `scripts/section_plate.py` | Numbered SVG section dividers (`sec-*.svg`) | Useful for long monograph/paper layouts; **skip** for short CLIs or clean Markdown `##` rhythm |
| `scripts/cartograph.py` | Orthogonal `strata` / `flow` / `bus` SVG diagrams | Great for layered architectures & edge labels; **skip** and draw custom SVG when illustrating bespoke math/geometry |
| `scripts/paper_plot.py` | Zero-dep `pareto`, `bars`, and academic `table` | Fast verified plots/tables from JSON; prefer local conda/Matplotlib for rich multi-panel figures |
| `scripts/cast.py` | Live PTY terminal capture to dual-theme SVG | Ideal for real CLI/test runs (auto-redacts `$HOME`, tokens, emails) |
| `scripts/provenance.py` | `assets/readme/provenance.json` ledger | Mandatory for custom/conda/browser assets (`provenance.py record ...`) |
| `scripts/verify_readme.py` | Physics, legibility, polarity & render QA gate | **Always run** (`--stamp --render-qa /tmp/readme_qa`) before finishing |
