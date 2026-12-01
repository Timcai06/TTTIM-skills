# Visual, Materiality & Composition Specification (`TTT-Readme-skill` v7)

## 1. Editorial Surface System (Monograph Default + Instrument Preset)

### Masthead (`scripts/masthead.py`, `840×276` transparent SVG)
- **Monograph (default, *Nature* × *Monocle* × *Stripe Press*)**:
  - 4 corner registration crosshairs (`+`), top `1:10` ruler ticks, asymmetric 2-column grid split at `x = 532`.
  - Left: `CrimsonPro-Italic` + `BigShoulders-Bold` `68px` display title + `16px` subtitle.
  - Right: 3-row `DM Mono` `13.5px` colophon (`RUNTIMES`, `SPEC & FONTS`, `SOURCE`), eliminating `shields.io` badge clutter.
  - Bottom: 4-column hairline KPI strip (`BigShoulders` `28px` values + `DM Mono` `13.5px` labels). Strictly **4 font sizes** (`13.5 / 16 / 28 / 68`).
- **Instrument (optional, *Linear* × *Teenage Engineering*)**:
  - `12px` viewfinder L-brackets, calibrated millimeter top ruler, signal-orange status dot, `BigShoulders` `68px` title, right `2×2` telemetry readout matrix, bottom runtime bar.

### Section Divider Plates (`scripts/section_plate.py`, `840×50` transparent SVG)
- Placed immediately beneath `<a id="<anchor>"></a>` to replace default GitHub `<h2>` rules:
  - Full-width hairline + `40px` left accent bar + `BigShoulders` `28px` index (`01`..`05`) + `20px` title + right-aligned `DM Mono` `13.5px` kicker (`PLATE I · SPECIMENS`) and `45°` accent diamond.
- Filenames MUST start with `sec-` so `verify_readme.py` validates transparent root and excludes them from figure caption checks.

### Three Distinct Content Archetypes (Never Repeat Consecutively)
1. **Archetype I — Tactile Specimen Spread (`browser_stage.py`)**: Open transparent `@2x` canvas (`1800px`) floating 2 overlapping physical sheets with `1px` specular top rim and layered elevation. Use at most **once** per README.
2. **Archetype II — Frameless Overlapping Loupe**: Crop `1.2×–1.4×` into real Before/After output without outer browser chrome wrappers.
3. **Archetype III — Topology Plate (`scripts/cartograph.py`)**:
   - **Monograph Plate Mode (default)**: corner registration crosshairs, `24px` subtle dot-matrix survey grid, `PLATE` header bar (`plate` + `rev` fields), `rx="0"` archival line frames (`fill="none"`, `vector-effect="non-scaling-stroke"`), `5px` L-shaped corner brackets, `3.5px` left accent bar on critical nodes, top-right `01..N` micro coordinate indices, filled `2.5px` source terminal dots, and auto-generated legend + `source · ... @{sha}`.
   - **Instrument Mode (`theme = "instrument"`)**: viewfinder L-brackets, `36px` `+` cross-grid, `[L1]` layer tags, `N01..N` indices, hollow source dots.
   - **Type scale**: strictly **2 sizes** (`14px` and `17px`) with embedded DM Mono WOFF2 subsetting (`svgfont.py`).

---

## 2. Legibility, Caption Grammar & Anti-Slop Rules

1. **Mobile Effective Font Size (`358px` column)**: `s_eff = font_size × 358 / viewBox_width`. Hard floor `5.5px` (`ERROR`); diagram target `≥ 6.5px` (`14px` in `760px` viewBox = `6.6px`). Adjacent SVG sizes step by `≥ 1.15×`, `≤ 4` distinct sizes per SVG.
2. **Left-Aligned Rhythm & Asymmetric Float Tip**: Keep navigation, intro, captions, and tables left-aligned (`≤ 40%` centered blocks). For compact side figures, `<img align="right" width="42%">` works without `<table>` borders (use only alongside short `3–5` line paragraphs so mobile columns stay readable).
3. **Caption Grammar**: Pair every non-hero, non-section figure with a left-aligned `<sub>` within 6 lines:
   `图 1　<b>短标题</b>。一句读法或结论。` / `Fig. 1  <b>Short title</b>. How to read or one finding.`
   Cap at `≤ 64` width units (CJK `1.0`, Latin `0.5`) and `≤ 4` list separators.
4. **Zero Construction Meta-Notes**: Never print `DESENSITIZED`, `AUTHENTIC RENDER`, `EXAMPLE`, `MOCKUP`, or `仅供示意` onto visuals.

---

## 3. Same-Polarity Surface & Materiality Tokens

| Token | Monograph Dark (`#0d1117`/`#22272e`) | Monograph Light (`#ffffff`) | Instrument Dark / Light |
| :--- | :--- | :--- | :--- |
| Outer canvas | `rgba(0,0,0,0)` | `rgba(0,0,0,0)` | `rgba(0,0,0,0)` |
| Primary ink / Muted | `#f3f1ec` / `#9da7b3` | `#161614` / `#59636e` | `#f0f6fc` / `#111315` |
| Hairline / Diagram line | `#30363d` / `#6e7681` | `#d0d7de` / `#8c959f` | `#2d333b` / `#cfd7df` |
| **5% Accent** | `#e0a96d` (archival amber) | `#9a6700` (deep ochre) | `#ff6b2b` / `#d9480f` (signal orange) |

---

## 4. Pass 3 QA & Blind Visual Critique (`880px` + `480px` + `390px`)

`verify_readme.py --stamp --render-qa /tmp/readme_qa` enforces APCA contrast (`|Lc| ≥ 45`), `document.fonts.ready`-awaited SVG bounding-box clipping/overlap, `390px` mobile reflow, vertical ink rhythm, and `provenance.json` checks, rendering `page_*_880.png`, `squint_*_480.png`, and `page_*_390.png`.
