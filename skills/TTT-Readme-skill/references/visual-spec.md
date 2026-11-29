# Visual, Scale & Surface Harmony Specification (`TTT-Readme-skill`)

## 1. Same-Polarity Surface Harmony & 5% Accent

Every visual must fuse into the reader's active GitHub theme without jarring high-contrast patches:

| Role | Dark Asset (`*-dark.svg` / `poster-*.png`) | Light Asset (`*-light.svg` / `poster-*-light.png`) |
| :--- | :--- | :--- |
| Outer canvas | **Transparent (`rgba(0,0,0,0)`)** | **Transparent (`rgba(0,0,0,0)`)** |
| Primary stage fill | `#0f141c` – `#121820` | `#f6f8fa` – `#ffffff` |
| Elevated card fill | `#151c26` | `#ffffff` / `#f0f3f6` |
| Hairline / frame (`1px`) | `#303943` / `#424a54` | `#d0d7de` / `#b7bec6` |
| Primary ink | `#e6edf3` | `#1f2328` |
| Secondary / muted ink | `#8b949e` | `#57606a` |
| **5% Project Accent** | Bright, readable project hue (e.g. `#e0a96d` warm amber, `#5eead4` mint, `#79c0ff` sky) | Rich, deeper counterpart (e.g. `#9a6700` amber, `#0f766e` forest, `#0969da` blue) |

### Handling Opposite-Polarity Source Material
- **Never** place raw `#ffffff` paper slabs directly inside a Dark Mode panel, or raw `#000000` slabs directly inside a Light Mode panel, and **never** build half-dark / half-light split-screen collages.
- For diagrams/specimens: render native dark and light variants.
- For monochrome white-paper documents (e.g., LaTeX interior pages): either compile a dark-proof edition or remap grayscale luminance via `tint_monochrome_surface(img, light=False)` in `scripts/editorial_panel.py` so paper maps to `#111720` and ink maps to `#e6edf3`.

---

## 2. Transparent Magazine Exhibition Panels (`scripts/editorial_panel.py`)

Canvas is fixed at **`WIDTH = 1800`**, **`MARGIN = 80`**, **`INNER_WIDTH = 1640`**.

### Approved High-Impact Layouts (Monumental Scale)
1. **Layout A — Single Monolith (`height ≈ 1340–1420`, inspired by `educanvas`)**:
   - Top rail (`y=35`, rule `y=86`) + Masthead (`y=108..340`)
   - **Single full-width hero frame**: `(80, 360, 1640, 820..880)` (`HERO_RADIUS = 14`, `cut = 0`)
   - Figure caption (`y = 360 + h + 24`) + optional 4-dot `timeline_rail` (first dot highlighted in `accent`).
2. **Layout B — Full-Width Hero + Asymmetric Detail Split (`height ≈ 1500–1560`, inspired by `sophon-poster-home`)**:
   - Top rail (`y=35`, rule `y=86`) + Masthead (`y=108..340`)
   - **Full-width hero frame**: `(80, 360, 1640, 640..680)` (`HERO_RADIUS = 14`, `cut = 0`)
   - **Asymmetric supporting row** (`28px` gap):
     - Left compact detail: `(80, y2, 532, 330..360)` (`DETAIL_RADIUS = 10`, `cut = 20`)
     - Right wide detail: `(640, y2, 1080, 330..360)` (`DETAIL_RADIUS = 10`, `cut = 24`)
   - Captions + `timeline_rail`.

### Banned Layouts
- **No 3-across portrait thumbnails**: `528px` wide A4/mobile columns shrink to `246px` on GitHub and become unreadable postage stamps. Crop/compose a `1640px`-wide macro spread instead.
- **No window-in-window nesting**: Do not draw fake browser chrome containing tiny sub-posters.

---

## 3. Transparent Hero SVG Spec (`hero-dark.svg` & `hero-light.svg`)

- **Dimensions**: `viewBox="0 0 840 188" width="840" height="188"`.
- **Transparent Root**: Do **not** draw an opaque `<rect width="840" height="188" fill="..."/>`. Use only a soft radial `<ellipse>` glow (`opacity="0.06"`) that fades to `stop-opacity="0"` well inside the edges, so the SVG blends into `#0d1117`, `#22272e`, `#ffffff`, and any IDE viewer with zero seam.
- **Typography & 5% Accent**:
  - Top & bottom calibrated hairlines (`x1="48" x2="792"`).
  - Uppercase monospace eyebrow (`10.5px`, `letter-spacing="2.2"`) flanked by a subtle `accent` diamond/dot marker.
  - Monumental title (`y="106"`, `44–48px`): italic serif + `/` (tinted with `accent` at `0.75` opacity) + bold sans-serif.
  - Calm 1-line subtitle (`y="140"`, `14px`, secondary ink).
