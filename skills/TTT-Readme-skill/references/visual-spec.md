# Visual, Materiality & Composition Specification (`TTT-Readme-skill` v5)

## 1. Three Distinct Spread Archetypes (Never Repeat Consecutively)

To avoid "script-generated template syndrome", assign **different** archetypes to consecutive showcase visuals on the same README:

### Archetype I — Tactile Specimen Spread (`画册跨页 / 层叠实物展台`)
- **Best for**: Document generators, compilers, reports, design systems, multi-view product outputs.
- **Structure**: Open transparent canvas (`1800px` `@2x`, no outer wrapper box). Place a compact editorial index at top-left, then float **2 overlapping or asymmetric physical sheets** (`.sheet` recessed at back + `.sheet-front` elevated `16–24px` higher in front with layered ambient shadow and `1px` specular top rim).
- **Scale rule**: Crop into the specimen (`1.2×–1.4×`) so actual body typography, charts, and tables are crisp at `880px` GitHub width without clicking to zoom.

### Archetype II — Frameless Overlapping Loupe (`去壳局部特写对比`)
- **Best for**: Before/After refactoring proof, UI/codebase upgrades, visual transformations.
- **Structure**: Never put a full-page screenshot inside a GitHub chrome box inside another poster frame (Droste nesting). Instead:
  - **Left (`Before`)**: Receding slice (`opacity: 0.78–0.84`, subtle `1px` hairline, no outer chrome) showing the raw starting state at readable close-up scale.
  - **Right (`After`)**: Elevated foreground loupe (`z-index: 2`, overlapping `Before` horizontally by `36–56px` with a soft directional cast shadow) showcasing the focal redesigned surface at dramatic scale. Depth and overlap communicate `Before → After` without cartoon arrows or wrapper boxes.

### Archetype III — Open-Canvas Topology (`开放画布无框结构图`)
- **Best for**: Engines, protocols, routing pipelines, CLI workflows.
- **Structure**: Draw nodes, hairlines, and typographic callouts directly on the transparent stage (`≥ 45%` open air) with zero outer card border. Match the shape to the source: layers for a verified stack, arrows for actual execution/build steps, branches for real fan-out.
- **Build the pair**: Import `SvgArchCanvas` and `export_arch_svg_pair` from `scripts/arch_diagram.py`. Define `build(palette)` to draw the same verified nodes and connectors and return its canvas; call `export_arch_svg_pair(build, "assets/readme")` from the target repo root. Leave the SVG root transparent (`rgba(0,0,0,0)`); never paint a full-canvas rect. Check dark ink/line contrast on GitHub Dark (`#0d1117`) and Dark Dimmed (`#22272e`), and light-theme artwork on Light (`#ffffff`).
- **Publish in view**: In an open Architecture & Structure section, use `<picture>` with a dark-scheme source for `./assets/readme/arch-dark.svg` and an `<img>` fallback for `./assets/readme/arch-light.svg` with alt text describing the flow. For a hybrid, place the annotated tree or module entrypoint table immediately below. No diagram, tree, table of entrypoints, or core explanation belongs inside a closed `<details>`, even indirectly; use `<details open>` if grouping is needed.

---

## 2. 90/10 Canvas Discipline & Anti-Slop Rules

1. **90% Visual / 10% Text**: Keep poster labels minimal—at most a short index tag (`01 / SPECIMEN`) and title anchor. Never add bottom walls of technical disclaimers.
2. **Zero Construction Notes on Canvas**: Never print `DESENSITIZED`, `AUTHENTIC GITHUB RENDER`, `DUAL THEME`, `EXAMPLE`, `MOCKUP`, or `仅供示意` onto an image.
3. **Optical Typography (`scripts/browser_stage.py`)**:
   - Bundled SIL OFL fonts: `BigShoulders-Bold` (condensed display), `CrimsonPro-Italic` (editorial serif), `DMMono-Regular` (tabular index/metrics), paired with `Helvetica Neue` / `PingFang SC`.
   - Use `font-feature-settings: "kern" 1, "liga" 1` and tight negative tracking (`-0.02em` to `-0.03em`) on large headlines, wide positive tracking (`+0.08em` to `+0.12em`) on `11–12px` uppercase mono indices.
   - Align page-level headings and blocks along **2 shared vertical x-anchors** (`x = 40px` left margin and `x = 340px` or `860px` secondary anchor in `900px` `@2x` CSS space).

---

## 3. Same-Polarity Surface & Materiality Tokens

| Token | Dark Spread (`poster-*.png`) | Light Spread (`poster-*-light.png`) |
| :--- | :--- | :--- |
| Outer canvas | `rgba(0, 0, 0, 0)` (transparent) | `rgba(0, 0, 0, 0)` (transparent) |
| Back sheet (`--paper`) | `#121821` | `#f8fafc` |
| Front elevated sheet (`--paper-front`) | `#161e29` | `#ffffff` |
| Specular top rim (`--rim`) | `rgba(255, 255, 255, 0.09)` | `rgba(255, 255, 255, 0.92)` |
| Sheet hairline (`--border`) | `rgba(255, 255, 255, 0.11)` | `rgba(24, 28, 32, 0.12)` |
| Primary ink (`--ink`) | `#edf2f7` | `#181c20` |
| Muted ink (`--muted`) | `#8b949e` | `#57606a` |
| **5% Project Accent** | Bright on dark (`#e0a96d`, `#5eead4`, `#79c0ff`) | Deep on light (`#9a6700`, `#0f766e`, `#0969da`) |

---

## 4. Transparent Hero SVG (`hero-dark.svg` & `hero-light.svg`)

- `viewBox="0 0 840 184" width="840" height="184"`, **transparent root** (soft centered `<ellipse>` glow only—no full-bleed `<rect>`).
- Calibrated hairlines (`x1="48" x2="792"`), 5% accent marker flanking a short uppercase eyebrow (`≤ 22` chars), `44–46px` italic serif + `/` + bold sans title, and a plain 1-line subtitle (`14px`).

---

## 5. Pass 3 Blind Visual Critique Rubric (`880px` + `480px` Squint)

When reviewing `page_dark_880.png`, `page_light_880.png`, `squint_dark_480.png`, and `squint_light_480.png` (ideally via an isolated read-only subagent with zero access to source code):
1. **3-Second `480px` Squint Test**: At `480px` width, can you immediately name each spread's single visual hero, and are key headlines inside spreads still legible? (If reduced to unreadable ant-text, **fail → crop closer**.)
2. **Zero Droste / Box Soup**: Count nested borders at any point. More than 2 concentric borders = **fail → strip outer wrapper or chrome**.
3. **Varied Vertical Rhythm**: Summarize each section's silhouette in two words (e.g. *Overlapping Sheets*, *Offset Loupe*, *Terminal Block*, *Three-Line Index*). Consecutive identical silhouettes = **fail → change one archetype**.
4. **Zero Meta-Noise**: Any self-congratulatory or construction label printed inside an image = **fail → delete**.
