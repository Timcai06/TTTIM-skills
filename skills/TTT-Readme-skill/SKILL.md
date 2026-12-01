---
name: TTT-Readme-skill
description: Create or refactor clean, Swiss-editorial GitHub READMEs (README.md and optional README.en.md) with codebase-first architecture maps visible on page load, transparent dual-theme visuals, Humanizer copy checks, and 480px visual QA. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial GitHub README (`TTT-Readme-skill`)

Design calm, human-crafted GitHub READMEs whose visuals sit naturally on GitHub's dark and light surfaces, avoid repetitive box templates, and read like an engineer with real print taste wrote them.

## Non-Negotiable Visual & Copy Laws

1. **Same-Polarity Surface & Tactile Materiality**:
   - Never mix dark and light slabs inside one image (zero white paper bricks on dark pages, zero `#000000` slabs on light pages).
   - Hero and architecture SVGs and exhibition PNGs use a **transparent outer root/canvas** (`rgba(0,0,0,0)`).
   - Prefer `scripts/browser_stage.py` (Headless Chromium `@2x` RGBA compositing) over flat PIL boxes so spreads gain true optical kerning, `1px` specular top rims, and soft layered sheet elevation (`scripts/editorial_panel.py` remains available when Chromium is absent).
2. **One Focal Hero, Varied Skeletons & Zero Box-in-Box**:
   - **Never repeat the same poster skeleton twice in a row** on one README (read `references/visual-spec.md` for the 3 distinct archetypes: *Tactile Specimen Spread*, *Frameless Overlapping Loupe*, and *Open-Canvas Topology*).
   - **Ban Droste / nested boxes**: never place a bordered poster inside a bordered GitHub chrome screenshot inside another bordered poster. Crop in (`1.3×–1.5×` close-up loupe) on the real interface, document page, or diagram—let open canvas and elevation depth separate layers instead of extra `1px` wrappers.
3. **90/10 Canvas Discipline & Zero Construction Notes**:
   - Treat posters as art objects, not annotated slides: keep text on the canvas under 10% (one calm index/title anchor + the real artifact itself).
   - **Never print meta-explanations on visuals**—ban words like `DESENSITIZED`, `AUTHENTIC RENDER`, `DUAL THEME`, `EXAMPLE`, `FOR ILLUSTRATION`, or `仅供示意` on any poster or SVG. Scrub private names/domains silently before rendering.
4. **5% Project-Adaptive Accent & Humanizer Copy** (read `references/humanizer.md`):
   - Derive 1 restrained dark/light accent pair from the repo's own palette (`≤ 5%` area).
   - Serve first-time visitors in 15 seconds: *(1) Real visual proof → (2) One-command install/run → (3) Product catalog → (4) Runtime prerequisites*.
   - Strip AI writing tells: zero buzzwords (*seamless, elevate, delve, publication-grade, 赋能, 打造, 沉淀, 闭环*), zero `"not just X, it's Y"` / `不仅…更…`, **at most 1 em dash (`—` / `——`) per file**, and **≤ 1–2 inline code pills per prose paragraph**.

5. **Open by default（好看的架构图与核心说明绝不默认关上）**: Put architecture/flow diagrams and topology spreads, curated trees, module entrypoint tables, and the core “How it works” explanation directly on the page. If grouping them, use `<details open>` with no closed ancestor. Reserve closed `<details>` only for secondary install variants, exhaustive CLI flag appendices, or historical commit footnotes.

## Mandatory Three-Pass Workflow

### Pass 1 — 先读代码仓库整理真实架构
Before writing any Markdown or drawing a visual, inspect the actual directory layout and manifests present (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`). Follow a real run, build, or install from its entrypoint through the files it calls. Note what crosses each process, storage, or external-service boundary and where the output goes. Verify each proposed path, node, and connection in source; do not copy stale docs or invent layers.

Every non-trivial repository README needs a visible **Architecture & Structure** section. Choose the form that answers the reader’s question:
- **A · Topology**: For a layered stack, execution/build pipeline, or hub-and-branch system, use `scripts/arch_diagram.py` to export `assets/readme/arch-dark.svg` and `arch-light.svg`. Keep the SVG root transparent on all three GitHub surfaces (see `references/visual-spec.md`).
- **B · Annotated tree**: When ownership matters more than flow, curate 10–22 lines using `├──` / `└──`. Give each meaningful directory or entry script a one-phrase responsibility. Omit `node_modules`, `.venv`, lockfiles, and build caches; never paste a raw `tree` dump.
- **C · Hybrid**: When both flow and ownership matter, place the SVG pair directly above a concise annotated tree or three-column **Module | Responsibility | Entrypoint** table.

With the evidence in hand, choose:
1. **Repo Archetype** (`references/archetypes.md`): *Showcase / Collection*, *Engine / Agent / Algorithm*, or *Profile / Portfolio*.
2. **Distinct Visual Skeletons** (`references/visual-spec.md`): Assign a *different* composition archetype to each visual block so consecutive sections never share the same frame formula; pick the 5% accent pair.
3. **Cut List**: Strip maintainer noise and draft plain prose following `references/humanizer.md` (target **80–125 lines**).

### Pass 2 — Tactile Asset Build & Authoring
1. **Exhibition Spreads** (`assets/readme/poster-<name>.png` & `poster-<name>-light.png`):
   - Render `1800px`-wide transparent `@2x` spreads via `scripts/browser_stage.py` using bundled SIL OFL fonts (`BigShoulders-Bold`, `CrimsonPro-Italic`, `DMMono-Regular`) and real compiled documents, UI close-ups, or vector topologies.
2. **Transparent Dual-Theme Hero SVG** (`assets/readme/hero-dark.svg` & `hero-light.svg`):
   - `viewBox="0 0 840 184"`, transparent root, calibrated hairlines, 5% accent marker, serif-italic + sans title, plain 1-line subtitle.
3. **Markdown Authoring**:
   - Write `README.md` (and `README.en.md` if bilingual, sharing identical `#id` anchors and assets).

### Pass 3 — 480px Squint Test, Polarity Check & Blind Visual Critique (Mandatory)
1. Run the validator, Humanizer linter, hash stamper, and full-page `880px` + `480px` renderer:
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
2. **480px 3-Second Squint & Blind Critique**:
   - Inspect `/tmp/readme_qa/squint_dark_480.png`, `squint_light_480.png`, `page_dark_880.png`, and `page_light_880.png` (and when subagents are available, dispatch an isolated read-only subagent with **only** those rendered PNGs—no source code—to score 1–10 against: *3-second focal clarity, zero nested box-in-box, zero skeleton repetition, and zero meta-noise text*).
3. Fix every structural or typographic flaw, re-run `verify_readme.py --stamp`, and remove `/tmp` scratch files.
