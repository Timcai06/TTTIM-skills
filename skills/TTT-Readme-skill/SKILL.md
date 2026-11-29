---
name: TTT-Readme-skill
description: Create or refactor clean, Swiss-editorial GitHub READMEs (README.md and optional README.en.md) with baseline-locked dark/light exhibition posters, transparent SVG heroes, Humanizer anti-AI copy checks, and multi-surface visual QA. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial GitHub README (`TTT-Readme-skill`)

Design clear, calm GitHub READMEs whose visuals sit naturally on GitHub's dark and light backgrounds and whose prose reads like a real engineer wrote it.

## Non-Negotiable Visual & Copy Laws

1. **Same-Polarity Surface Harmony**:
   - Never mix dark and light slabs inside the same image (no split dark/light collages, no bright `#ffffff` paper blocks on a dark poster, no `#000000` bricks on a light poster).
   - Dark assets (`*-dark.svg`, `poster-*.png`) use dark internal stages (`#0f141c`–`#151c26`) on a **transparent outer canvas**; light assets (`*-light.svg`, `poster-*-light.png`) use light stages (`#f7f9fc`–`#ffffff`) on a **transparent outer canvas**.
   - **Hero SVGs use a transparent root** (no full-size background `<rect>`), avoiding visible boxes on GitHub Dark (`#0d1117`), Dark Dimmed (`#22272e`), Light (`#ffffff`), and IDE previews.
2. **Full-Width Scale & Optical Baseline Lock**:
   - Primary poster frames span the full **`1640px` inner width** (`640–840px` tall). Never shrink portrait pages into 3 narrow columns or draw window-in-window mockups.
   - Lock masthead typography to a **shared horizontal baseline** (`anchor="ls"`, read `references/visual-spec.md`): giant display title on the left, 1 short italic line (≤ 5 words) + 1 short mono tag (≤ 26 chars) on the right (`x = 1080`).
   - **Never repeat a poster headline or write promotional slogans inside the specimen frame**—show real interfaces, rendered documents, or realistic repo/output previews with ≥ 8% internal breathing margin.
   - Avoid stacking captions and timeline rails into a cramped bottom sandwich; omit the bottom timeline rail unless illustrating an actual multi-step execution trace.
3. **5% Project-Adaptive Accent**:
   - Derive 1 restrained dark/light accent pair from the target repo's tokens or domain mood (≤ 5% area: rail square, short rule lead, active dot, or 1 key highlight).
4. **Humanizer Copy & Visitor-First Hierarchy** (read `references/humanizer.md`):
   - Serve first-time visitors in 15 seconds: *(1) Real visual output → (2) One-command install/run → (3) Product catalog → (4) Runtime prerequisites*. Keep maintainer files (`AGENTS.md`, symlink scripts, CI notes) out of product tables.
   - **Strip AI writing tells**: zero buzzwords (*seamless, elevate, delve, publication-grade, 赋能, 打造, 沉淀, 闭环*), zero `"not just X, it's Y"` / `不仅…更…` clichés, **at most 1 em dash (`—` / `——`) per file**, and **≤ 1–2 inline code pills per prose paragraph**.

## Mandatory Three-Pass Workflow

### Pass 1 — Brief & Cut List
Inspect the target repo (entrypoints, `Makefile`/`package.json`/`pyproject.toml`, `docs/`, tests, CSS tokens) and decide:
1. **Archetype** (`references/archetypes.md`): *Showcase / Collection*, *Engine / Agent / Algorithm*, or *Profile / Portfolio*.
2. **Palette & Layout** (`references/visual-spec.md`): Project-derived 5% accent pair + **Single Full-Width Stage (`1640×780..840`)**, **Full-Width Hero + Asymmetric Split (`1640×660` + `532/1080`)**, or **Before/After Comparison Split (`before_after_split()`, real same-polarity renders + desensitized private names)**.
3. **Cut List**: Remove maintainer noise and draft plain, direct copy following `references/humanizer.md` (target **80–125 lines**).

### Pass 2 — Asset Build & Authoring
1. **Exhibition Posters** (`assets/readme/poster-<name>.png` & `poster-<name>-light.png`):
   - Build via `scripts/editorial_panel.py` using baseline-locked `masthead()` and bundled SIL OFL fonts (`BigShoulders-Bold`, `CrimsonPro-Italic`, `DMMono-Regular`).
2. **Transparent Dual-Theme Hero SVG** (`assets/readme/hero-dark.svg` & `hero-light.svg`):
   - `viewBox="0 0 840 184"`, transparent root, calibrated hairlines, 5% accent marker, serif-italic + sans title, plain 1-line subtitle.
3. **Markdown Authoring**:
   - Write `README.md` (and `README.en.md` if bilingual, keeping identical `#id` anchors, shared assets, and natural English phrasing).

### Pass 3 — Humanizer, Polarity & Visual QA (Mandatory)
1. Run the bundled validator, Humanizer linter, hash stamper, and 3-surface renderer:
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
   Fix every reported broken link, inline-code pill cluster, AI buzzword / em-dash warning, or polarity clash.
2. Visually inspect `/tmp/readme_qa/qa_*.png` across `#0d1117`, `#22272e`, and `#ffffff`:
   - Confirm left/right masthead baselines align horizontally with generous center breathing space.
   - Confirm text inside frames has comfortable line spacing and ≥ 8% margin from borders, with no crowded bottom captions.
3. Re-run until zero warnings remain, then delete `/tmp` scratch files.
