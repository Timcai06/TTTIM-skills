# Visual, Materiality & Composition Specification (`TTT-Readme-skill` v8)

## 1. Three Editorial Surface Presets (`monograph` | `paper` | `instrument`)

### Masthead (`scripts/masthead.py`, `840×276` / `840×284` transparent SVG)
- **`monograph` (default, *Nature* × *Monocle* × *Stripe Press*)**: 4 corner registration crosshairs (`+`), top `1:10` ruler ticks, asymmetric 2-column grid (`CrimsonPro-Italic` + `BigShoulders-Bold` `68px` title, right 3-row `DM Mono` colophon), bottom 4-column hairline KPI strip. Strictly 4 font sizes (`13.5 / 16 / 28 / 68`).
- **`paper` (AI Conference / *Nature Machine Intelligence* / *Distill.pub*)**: Iconic academic **double-hairline top & bottom rules** (`1.8px` + `0.8px`), `64px` `CrimsonPro-Italic` + `BigShoulders-Bold` paper title, `16px` technical subtitle, optional `authors` / venue line (`13.5px` `DM Mono`), right 3-row artifact card (`TASK`, `STACK`, `EVAL`), and bottom 4-column empirical headline KPI strip. Default accent: `#8fe3c0` (dark) / `#1d6a4f` (light) pine/mint.
- **`instrument` (*Linear* × *Teenage Engineering*)**: `12px` viewfinder L-brackets, calibrated millimeter ruler, signal-orange status dot, right `2×2` telemetry matrix, bottom runtime bar.

### Section Divider Plates (`scripts/section_plate.py`, `840×50` / `840×52` transparent SVG)
- Placed immediately beneath `<a id="<anchor>"></a>` to replace default GitHub `<h2>` rules.
- `monograph`: top hairline + `40px` accent bar + `BigShoulders` `28px` index + `20px` title + `15.5px` kicker + accent diamond.
- `paper`: double-hairline journal rule + `CrimsonPro-Italic` `§ 01` (`26px`) + `20px` title + `15.5px` academic running head (`SECTION II · METHOD`).
- Filenames MUST start with `sec-` so `verify_readme.py` validates transparent root and excludes them from figure caption checks.

### Content Archetypes (Never Repeat Consecutively)
1. **Archetype I — Tactile Specimen Spread (`browser_stage.py`)**: Open transparent `@2x` canvas (`1800px`) floating 2 overlapping physical sheets with `1px` specular top rim. Use at most **once** per README.
2. **Archetype II — Frameless Overlapping Loupe**: Crop `1.2×–1.4×` into real Before/After output without outer browser chrome.
3. **Archetype III — Method / Topology Plate (`scripts/cartograph.py`)**:
   - Supports `theme = "monograph"` (default), `"paper"` (journal double-rule header + `FIG. 2` plate), `"instrument"`, and `"minimal"`.
   - Supports edge data/tensor annotations via `label = "h in R^d"` on `[[edges]]`, `external = true` `45°` hatched blocks for frozen backbones/external APIs, `rx="0"` archival line frames, L-brackets, `01..N` node indices, and strictly 2 font sizes (`14px` / `17px`).
4. **Archetype IV — Quantitative Scientific Figure (`scripts/paper_plot.py` or Local Conda/Matplotlib Export)**:
   - Built-in stdlib SVG generator (`paper_plot.py pareto` / `bars` / `table`) with SurveyReticle L-bracket focal markers, `± std` error whiskers, and academic Markdown tables (`↑`/`↓`, **bold** best, *italic* second-best).
   - For multi-panel `2×2` surveys, `1:5` topographic contours, ridgeline KDEs, or training/loss curves, export directly from the repo's local **conda / Python scientific stack** (see §4 below).

---

## 2. Legibility, Caption Grammar & Anti-Slop Rules

1. **Mobile Effective Font Size (`358px` column)**: `s_eff = font_size × 358 / viewBox_width`. Hard floor `5.5px` (`ERROR`); target `≥ 6.5px` (`14px` in `760px` viewBox = `6.6px`; `15.5px` in `840px` = `6.6px`). Adjacent SVG sizes step by `≥ 1.15×`, `≤ 4` distinct sizes per SVG.
2. **Left-Aligned Rhythm & Asymmetric Float Tip**: Keep navigation, abstract, captions, and tables left-aligned (`≤ 40%` centered blocks). `<img align="right" width="42%">` works without `<table>` borders alongside short `3–5` line paragraphs.
3. **Academic Caption Grammar**: Pair every non-hero, non-section figure with a left-aligned `<sub>` within 6 lines:
   `图 1　<b>短标题</b>。一句读法或实证结论。来源：...` / `Fig. 1  <b>Short title</b>. How to read or verified finding. Source: ...`
   Cap at `≤ 64` width units (CJK `1.0`, Latin `0.5`) and `≤ 4` list separators.
4. **Zero Construction Meta-Notes**: Never print `DESENSITIZED`, `AUTHENTIC RENDER`, `EXAMPLE`, `MOCKUP`, or `仅供示意` onto visuals.

---

## 3. Same-Polarity Surface & Scientific Survey Palette

| Token | Monograph Dark / Light | Paper Scientific Dark / Light (`sci_plot.py` aligned) | Instrument Dark / Light |
| :--- | :--- | :--- | :--- |
| Outer canvas | `rgba(0,0,0,0)` | `rgba(0,0,0,0)` | `rgba(0,0,0,0)` |
| Primary ink / Muted | `#f3f1ec` / `#9da7b3` vs `#161614` / `#59636e` | `#edf2f7` / `#a6b0bb` vs `#1b1d1c` / `#5a626a` | `#f0f6fc` / `#9da7b3` vs `#111315` / `#57606a` |
| Grid / Spine | `#30363d` / `#6e7681` vs `#d0d7de` / `#8c959f` | `#344150` / `#778493` vs `#d8dee4` / `#6e777f` | `#2d333b` / `#6e7681` vs `#cfd7df` / `#8c959f` |
| **Primary / Focal Accent** | `#e0a96d` / `#9a6700` | `#8fe3c0` + `#e8a25c` vs `#1d6a4f` + `#c26d27` | `#ff6b2b` / `#d9480f` |

---

## 4. Exporting Local Conda / Matplotlib Paper Figures for GitHub READMEs

When a modeling or AI repository already generates real plots via local **conda / Python (`matplotlib`, `scipy`, `numpy`, or `TTT-MonoPDF-skill/scripts/sci_plot.py`)**, reuse that real pipeline instead of redrawing simplified charts:
1. **Dual-Theme Transparent Export**: Save paired `<stem>-dark.png` and `<stem>-light.png` (or `.svg`) with `fig.patch.set_alpha(0.0)`, `ax.patch.set_alpha(0.0)`, `savefig(..., transparent=True, dpi=300)` using the §3 **Paper Scientific Dark / Light** tokens (light: `#1b1d1c` ink, `#1d6a4f` pine, `#2878a5` steel, `#c26d27` ochre; dark: `#edf2f7` ink, `#8fe3c0` mint, `#80bce1` sky, `#e8a25c` amber).
2. **Zero Boxed Matplotlib Defaults**: Remove top and right spines (`ax.spines[['top','right']].set_visible(False)`), keep grid lines subtle (`0.5pt`), use tabular figures, and size fonts so mobile `358px` effective size stays `≥ 6.5px` (at `170 mm` width, use `≥ 9pt` tick/axis labels).
3. **Provenance Binding**: Always register exported figures with `python3 scripts/provenance.py record --repo . --cmd "<conda plot cmd>" --input <plot_script.py> --input <data.csv> assets/readme/<stem>-dark.png assets/readme/<stem>-light.png`.

---

## 5. Pass 3 QA & Blind Visual Critique (`880px` + `480px` + `390px`)

`verify_readme.py --stamp --render-qa /tmp/readme_qa` enforces APCA contrast (`|Lc| ≥ 45`), `document.fonts.ready`-awaited SVG bounding-box clipping/overlap, `390px` mobile reflow, vertical ink rhythm, and `provenance.json` checks, rendering `page_*_880.png`, `squint_*_480.png`, and `page_*_390.png`.
