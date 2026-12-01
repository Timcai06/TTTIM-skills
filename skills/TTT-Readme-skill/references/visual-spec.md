# Visual, Materiality & Composition Specification (`TTT-Readme-skill` v6)

## 1. Three Distinct Spread Archetypes (Never Repeat Consecutively)

To avoid template fatigue, assign **different** compositions to consecutive visuals on one README:

### Archetype I — Tactile Specimen Spread (`画册跨页 / 层叠实物展台`)
- **Best for**: Document generators, compilers, reports, design systems, multi-view product outputs.
- **Structure**: Open transparent canvas (`1800px` `@2x`, no outer wrapper box). Float **2 overlapping physical sheets** (`.sheet` recessed + `.sheet-front` elevated `16–24px` with ambient shadow and `1px` specular top rim).
- **One elevated object per page**: Use this physical elevation at most once per README; keep all other diagrams flat so the single specimen keeps its material weight.

### Archetype II — Frameless Overlapping Loupe (`去壳局部特写对比`)
- **Best for**: Before/After refactoring proof, UI/codebase upgrades, visual transformations.
- **Structure**: Crop `1.2×–1.4×` into real output without outer GitHub chrome frames: **Left (`Before`)** receding slice (`opacity: 0.78–0.84`, `1px` hairline) overlapped horizontally `36–56px` by **Right (`After`)** elevated foreground loupe.

### Archetype III — Declarative Open-Canvas Topology (`cartograph.py`)
- **Best for**: Engines, SDK pipelines, CLI command trees, monorepo strata.
- **Line-or-fill rule**: Never stack tinted fills, borders, dividers, and pill backgrounds inside one diagram card. `cartograph.py` renders nodes with `fill="none"` and `1px` hairlines (`rx="2"`, `vector-effect="non-scaling-stroke"`), reserving a `45°` hatch `<pattern>` strictly for `external = true` nodes and dashed `8 3 2 3` rects for process/filesystem boundaries.
- **Build the pair**: Start from `scripts/deps.py --spec`, prune to `≤ 12` verified nodes, and render `assets/readme/arch-dark.svg` + `arch-light.svg`:
  ```bash
  python3 scripts/cartograph.py arch.toml --out assets/readme --stem arch --repo .
  ```
- **Spec schema summary**:
  - Top-level: `title`, `desc`, `layout` (`"strata"` or `"bus"`), `width` (`720`), `source` (`"import scan @{sha}"`), `accent_dark`, `accent_light`.
  - `[[layers]]`: `id`, `label` (top-to-bottom order, `strata` only).
  - `[[nodes]]`: `id`, `label`, `note`, `layer` (or `parent`, `group` in `bus`), `volume`, `external`, `accent`.
  - `[[edges]]`: `from`, `to`, `kind` (`sync` | `async` | `write`), `weight` (`1..3`), `critical` (single connected chain animates with `prefers-reduced-motion` fallback).
  - `[[boundaries]]`: `label`, `members = [...]`.
- **Legend + source stamp**: Automatically appends only the line/fill tokens actually used, plus a right-aligned `source · <origin> @<sha>` stamp.

---

## 2. Type Scale, Legibility & Swiss Rhythm

1. **Diagram & Hero Type Scale**:
   - **Cartograph diagrams**: strictly **2 sizes** — `14px` (notes, layer labels, legend, source) and `17px` (node labels, weight `500`), with embedded DM Mono WOFF2 subsetting (`svgfont.py`).
   - **Mobile effective size (`358px` column)**: `s_eff = font_size × 358 / viewBox_width`. Must stay `≥ 6.5px` (hard floor `5.5px` triggers `ERROR`). Adjacent sizes in any SVG should step by `≥ 1.15×`, with `≤ 4` distinct sizes per SVG.
   - **Hero SVG (`hero-dark.svg` & `hero-light.svg`)**: `viewBox="0 0 840 184"`, transparent root, calibrated hairlines, eyebrow `≥ 13.5px` (`≤ 22` chars), `44–46px` italic serif + `/` + bold sans title, `16px` 1-line subtitle.
2. **Left-Aligned Grid & Asymmetric Float Tip**:
   - Keep `<h2>` headings, badges, navigation, captions, and tables **left-aligned** (`≤ 40%` centered blocks).
   - For narrow side visuals, `<img align="right" width="42%">` creates magazine wrap without `<table>` borders—use only alongside short paragraphs (`3–5` lines) so mobile (`390px`) text columns do not pinch awkwardly.
3. **Caption Grammar**:
   - Pair every non-hero figure with a left-aligned `<sub>` within 6 lines:
     `图 1　<b>短标题</b>。一句读法或结论。` / `Fig. 1  <b>Short title</b>. How to read or one finding.`
   - Cap at `≤ 64` width units (CJK `1.0`, Latin `0.5` ≈ 2 lines at `880px`) and `≤ 4` list separators.
4. **90/10 Canvas & Zero Construction Notes**:
   - Never print `DESENSITIZED`, `AUTHENTIC GITHUB RENDER`, `DUAL THEME`, `EXAMPLE`, `MOCKUP`, or `仅供示意` on any image.

---

## 3. Same-Polarity Surface & Materiality Tokens

| Token | Dark Surface (`#0d1117` / `#22272e`) | Light Surface (`#ffffff`) |
| :--- | :--- | :--- |
| Outer canvas | `rgba(0, 0, 0, 0)` (transparent) | `rgba(0, 0, 0, 0)` (transparent) |
| Back / Front spread sheet | `#121821` / `#161e29` | `#f8fafc` / `#ffffff` |
| Specular rim / Hairline | `rgba(255,255,255,0.09)` / `0.11` | `rgba(255,255,255,0.92)` / `rgba(24,28,32,0.12)` |
| Primary ink / Muted ink | `#edf2f7` / `#9da7b3` (APCA `≥ 45` on dimmed) | `#181c20` / `#59636e` |
| Diagram line / Hatch | `#6e7681` | `#8c959f` |
| **5% Project Accent** | Bright on dark (`#e0a96d`, `#5eead4`, `#79c0ff`) | Deep on light (`#9a6700`, `#0f766e`, `#0969da`) |

---

## 4. Pass 3 QA & Blind Visual Critique (`880px` + `480px` + `390px`)

`verify_readme.py --stamp --render-qa /tmp/readme_qa` enforces APCA contrast (`|Lc| ≥ 45`), SVG bounding-box clipping/overlap, `390px` mobile reflow, vertical ink rhythm, and provenance checks, and renders `page_*_880.png`, `squint_*_480.png`, and `page_*_390.png`:
1. **3-Second `480px` Squint**: Single focal hero per section; spread headlines readable without zooming.
2. **390px Mobile Legibility**: No table/nav overflow; SVG text crisp and unclipped.
3. **Zero Droste / Skeleton Repetition**: No consecutive matching section silhouettes; dHash distance `≥ 10` between adjacent PNGs.
4. **Zero Meta-Noise & Zero Mockups**: Every image tracked in `provenance.json`; zero placeholder slogans.
