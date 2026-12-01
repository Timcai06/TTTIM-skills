---
name: TTT-Readme-skill
description: Create or refactor clean, Swiss-editorial and top-tier AI-paper GitHub READMEs (README.md and optional README.en.md) with monograph/paper mastheads, SVG section plates, scientific quantitative figures (paper_plot.py or local conda/matplotlib dual-theme exports), real evidence capture (terminal replays, import graphs), and 390px/480px/880px legibility gates. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial & AI-Paper GitHub README (`TTT-Readme-skill`)

Design monograph-caliber or top-tier AI-conference (*Nature Machine Intelligence* / *NeurIPS* / *Distill.pub*) GitHub READMEs whose visuals sit natively on dark and light surfaces, prove real execution, and stay legible on mobile.

## Non-Negotiable Visual & Copy Laws

1. **Same-Polarity Surface & One Elevated Object**:
   - Never mix dark and light slabs inside one image (zero white Matplotlib/PDF bricks on dark pages). Masthead, section plates, topology/data SVGs, and exhibition PNGs use a **transparent outer root/canvas** (`rgba(0,0,0,0)`).
   - Allow at most **one** elevated spread (`scripts/browser_stage.py` `@2x` RGBA with `1px` specular rim and shadow) per page; keep all other diagrams and scientific charts flat.
2. **Asymmetric Masthead, Section Plates & Zero Badge Walls**:
   - Replace centered banners and plastic `shields.io` badge rows with `scripts/masthead.py` (`theme = "monograph"` default, `"paper"` for AI/research repos, `"instrument"` for systems tools) and `scripts/section_plate.py` (`sec-*.svg` paired with `<a id="..."></a>`).
   - Keep body copy, navigation, captions, and tables **left-aligned** (`≤ 40%` centered blocks). Ban Droste nested boxes and consecutive skeleton repetition.
3. **90/10 Canvas Discipline & Academic Caption Grammar**:
   - Keep text on posters under 10%, with **zero construction meta-notes** (`DESENSITIZED`, `AUTHENTIC RENDER`, `EXAMPLE`, `仅供示意`).
   - Pair every non-hero, non-section figure with a left-aligned `<sub>` caption (`≤ 64` width units, `≤ 4` enumerations): *Index + short title + how to read or one verified finding + source*.
4. **Restrained Scientific Palette & Humanizer Copy** (`references/humanizer.md`):
   - Reserve 1 dark/light accent pair (`monograph`: `#e0a96d`/`#9a6700`; `paper`: `#8fe3c0`/`#1d6a4f` pine/mint + `#e8a25c`/`#c26d27` amber; `instrument`: `#ff6b2b`/`#d9480f`).
   - Strip AI buzzwords, unverified SOTA claims, binary clichés, `> 1` collapsed em-dash run per file, and `> 2` inline-code pills per prose paragraph.
5. **Open by Default**: Keep method/topology plates, quantitative figures, curated trees, and core explanations visible on page load (or `<details open>`). Reserve closed `<details>` for alternate installs, exhaustive CLI flags, or BibTeX.
6. **Zero-Mockup Evidence**: Every `./assets/readme/*` image must have an entry in `assets/readme/provenance.json`. `masthead.py`, `section_plate.py`, `cartograph.py`, `paper_plot.py`, and `cast.py` record provenance automatically; local conda/Matplotlib exports or hand-made assets require `provenance.py record --input <script/data>`.

## Mandatory Three-Pass Workflow

### Pass 1 — Fingerprint & Static Dependency Probe
1. Run `scripts/probe.py <repo>` to identify manifests, entrypoints, test/dev commands, and repo gene (`cli`, `sdk`, `ml`, `webapp`, `monorepo`).
2. Run `scripts/deps.py <repo> --depth 2 --entry <entrypoint> --spec /tmp/arch.toml` to extract real static imports and a draft TOML spec. Inspect real experiment logs, JSON/CSV metrics, or local conda/Python plotting scripts in the repo.
3. Choose the matching narrative from `references/archetypes.md` (use the **AI Paper / Research Artifact** skeleton for ML, modeling, or algorithm repos) and target **85–135 lines**.

### Pass 2 — Masthead, Section Plates, Quantitative Figures & Authoring
1. **Masthead & Section Plates**: Author `assets/readme/hero.toml` and `sections.toml` (`theme = "monograph"` | `"paper"` | `"instrument"`), then run `scripts/masthead.py` and `scripts/section_plate.py`.
2. **Method / Topology Plate**: Render `assets/readme/arch-{dark,light}.svg` via `scripts/cartograph.py` (supports edge tensor/data labels `label = "h in R^d"`, `external = true` hatched frozen backbones, legend & `@{sha}` stamp).
3. **Quantitative Figures & Academic Tables** (critical for AI/modeling repos):
   - Use `scripts/paper_plot.py` (`pareto`, `bars`, `table`) to render transparent dual-theme Pareto/ablation SVGs and verified academic Markdown tables (`↑`/`↓`, **bold** best, *italic* second-best, `± std`) directly from real JSON metrics.
   - When the repo already has local **conda / Python (`matplotlib`/`scipy`/`numpy`)** plotting scripts (such as 2×2 composite surveys, 1:5 topographic contours, ridgeline KDEs, or training curves), **re-run them directly in the local conda env** with `transparent=True` and matched dual-theme palettes (`references/visual-spec.md` §4), then record via `provenance.py record`.
4. **Live CLI Replays & Spreads**: Capture PTY sessions with `scripts/cast.py` for CLIs, render at most one `@2x` spread via `scripts/browser_stage.py`, and author `README.md` (+ optional `README.en.md` sharing `#id` anchors).

### Pass 3 — Legibility, Geometry & 880/480/390 Visual QA (Mandatory)
1. Run the full gate:
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
2. **Fix every `ERROR` (exit code 1) and review all `WARN`s**: Visually inspect `page_dark_880.png`, `page_light_880.png`, `page_dark_390.png`, `squint_dark_480.png`, and `squint_light_480.png`.
3. Re-run `verify_readme.py --stamp`, confirm zero `ERROR`s, and clean `/tmp` scratch files.
