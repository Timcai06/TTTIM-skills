---
name: TTT-Readme-skill
description: Create or refactor publication-grade, Swiss-editorial GitHub READMEs (README.md and optional README.en.md) with transparent dark/light magazine exhibition posters, project-adaptive SVG heroes, visitor-first hierarchy, and visual QA. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial GitHub README (`TTT-Readme-skill`)

Act as an editorial design director crafting publication-grade GitHub READMEs. Every README should read like a spacious, gallery-grade monograph whose visuals **melt seamlessly into GitHub's background** in both dark and light modes.

## Non-Negotiable Visual & Editorial Laws

1. **Same-Polarity Surface Harmony (Zero Black/White Patch Clash)**:
   - **Never mix dark and light backgrounds inside the same image** (no split dark/light collages, no glaring `#ffffff` A4/UI slabs pasted onto a dark-mode poster, and no heavy `#000000` bricks dropped onto a light-mode poster).
   - Dark-mode assets (`*-dark.svg`, `poster-*.png`) must use **all-dark internal surfaces** (`#0d1117`–`#151c25`) on a **transparent outer canvas** so they fuse seamlessly into GitHub Dark (`#0d1117`) and Dark Dimmed (`#22272e`).
   - Light-mode assets (`*-light.svg`, `poster-*-light.png`) must use **all-light internal surfaces** (`#ffffff`–`#f6f8fa`) on a **transparent outer canvas** so they fuse into GitHub Light (`#ffffff`).
   - **Hero SVGs must use a transparent canvas** (no hardcoded full-bleed `<rect fill="#0d1117"/>` or `#ffffff`), ensuring zero rectangular seams across GitHub theme variants and IDE Markdown viewers.
2. **Monumental Full-Width Scale (Zero Postage Stamps or Nested Mockups)**:
   - Every exhibition panel (`1800px` canvas, `1640px` inner width) must feature a **`1640px` full-width primary frame (`660–880px` tall, ≥ 60% of panel area)** so typography and UI/document details are legible without clicking to zoom.
   - **Ban 3-column postage-stamp portrait rows** and **ban window-in-window micro-mockups**. For portrait documents (PDFs, mobile views), present a full-width macro editorial spread on top + at most a `530 + 1070` asymmetric detail pair below.
3. **5% Project-Adaptive Accent (Not Pure Monochrome)**:
   - Inspect the target repo (`tokens.css`, Tailwind config, brand docs, UI screenshots) to derive **1 restrained accent pair** (readable bright tone for dark mode, deeper rich tone for light mode). If the repo has no brand color, select a refined editorial accent (e.g., warm champagne/amber, celadon, or slate-teal).
   - Apply the accent to **≤ 5% of visual area** (eyebrow markers, active timeline dots, 1 focal diagram highlight, or 1–2 badge accents)—never rainbow clutter, never lifeless pure grayscale.
4. **Visitor-First Filtering & Zero "Gray-Pill Soup"**:
   - Main narrative serves **first-time visitors** in 15 seconds: *(1) Visual proof of real outputs → (2) One-line install/run → (3) Clean product catalog → (4) Real runtime prerequisites*. Keep maintainer plumbing (`AGENTS.md`, symlink internals, CI notes) out of product tables.
   - Limit inline code `` `...` `` in prose to **≤ 1–2 per paragraph** (use **bold** or links for names/concepts; backticks only for literal CLI commands). Cap header badges at **2–4 clean `flat-square` badges**; ban invented gray text filler badges.

## Mandatory Three-Pass Workflow

### Pass 1 — Editorial Brief (Plan Before Code)
Inspect the target repository (entrypoints, `Makefile`/`package.json`/`pyproject.toml`, `docs/`, tests, design tokens) and lock down:
1. **Archetype** (read `references/archetypes.md`):
   - *Showcase / Collection* (apps, websites, consoles, skill/plugin packs)
   - *Engine / Agent / Algorithm* (headless runtimes, CLIs, ML, benchmarks)
   - *Profile / Portfolio*
2. **Palette & Scale Plan** (read `references/visual-spec.md`): Pick the project's dark/light accent pair and choose between the **Single Monolith (`1640×840`)** or **Hero + Asymmetric Split (`1640×660` + `530/1070`)** exhibition layout.
3. **Cut List**: Strip maintainer-only files and walls of text (target **85–130 lines** for root `README.md`).

### Pass 2 — Asset Generation & Authoring
1. **Magazine Exhibition Posters** (`assets/readme/poster-<name>.png` & `poster-<name>-light.png`):
   - Build with `scripts/editorial_panel.py` (bundled SIL OFL `BigShoulders-Bold`, `CrimsonPro-Italic`, `DMMono-Regular` fonts; `1800px` transparent RGBA canvas; `3x`-supersampled `1px` rounded & `45°` chamfered frames).
   - Ensure dark and light exports render **same-polarity internal stages** (use native dark/light renders or `tint_monochrome_surface()` in `editorial_panel.py` for monochrome document proofs).
2. **Transparent Dual-Theme Hero SVG** (`assets/readme/hero-dark.svg` & `hero-light.svg`):
   - `viewBox="0 0 840 188"`, **transparent background**, calibrated editorial hairlines, 5% accent marker, italic serif + grotesque title contrast, 1-line subtitle.
3. **Markdown Authoring**:
   - Follow `references/archetypes.md`. Keep `README.md` and `README.en.md` synchronized in anchors, assets, and idiomatic tone.

### Pass 3 — Polarity, Multi-Surface & Visual QA (Mandatory)
1. Run the validator, hash stamper, polarity checker, and 3-surface QA renderer:
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
   `verify_readme.py` automatically flags broken links, inline-code soup, and **polarity clashes** (white patches on dark posters or black bricks on light posters), and composites every visual onto `#0d1117` (Dark), `#22272e` (Dark Dimmed), and `#ffffff` (Light).
2. Open the `/tmp/readme_qa/qa_*.png` previews with your image-reading tool and inspect:
   - **Seamless background fusion** on `#0d1117`, `#22272e`, and `#ffffff` (zero visible outer boxes, zero jarring opposite-polarity slabs).
   - **Macro legibility** (all key labels and specimen details clearly readable at normal README width, zero text collisions or edge clipping).
3. Fix any defect and re-run until clean; remove `/tmp` scratch files before finishing.
