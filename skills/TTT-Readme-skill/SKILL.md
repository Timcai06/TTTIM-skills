---
name: TTT-Readme-skill
description: Create or refactor clean, Swiss-editorial GitHub READMEs (README.md and optional README.en.md) with monograph mastheads, SVG section plates, real evidence capture (terminal replays, import graphs), font-embedded dual-theme topology plates, and 390px/480px/880px legibility gates. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial GitHub README (`TTT-Readme-skill`)

Design monograph-caliber, left-aligned GitHub READMEs whose visuals sit naturally on GitHub's dark and light surfaces, prove real execution, and stay legible on mobile.

## Non-Negotiable Visual & Copy Laws

1. **Same-Polarity Surface & One Elevated Object**:
   - Never mix dark and light slabs inside one image. Masthead, section plate, topology SVGs, and exhibition PNGs use a **transparent outer root/canvas** (`rgba(0,0,0,0)`).
   - Allow at most **one** elevated spread (`scripts/browser_stage.py` `@2x` RGBA with `1px` specular rim and shadow) per page; keep all other diagrams flat.
2. **Asymmetric Masthead, Section Plates & Zero Badge Walls**:
   - Replace centered banners and plastic `shields.io` badge rows with `scripts/masthead.py` (embedded SIL OFL display fonts, corner registration crosshairs, right colophon, 4-column KPI strip) and `scripts/section_plate.py` (transparent SVG section dividers paired with `<a id="..."></a>` anchors).
   - Keep body copy, navigation, captions, and tables **left-aligned** (`≤ 40%` centered blocks). Never repeat the same spread skeleton consecutively or nest bordered boxes (ban Droste frames).
3. **90/10 Canvas Discipline & Caption Grammar**:
   - Keep text on posters under 10%, with **zero construction meta-notes** (`DESENSITIZED`, `AUTHENTIC RENDER`, `EXAMPLE`, `仅供示意`).
   - Pair every non-hero, non-section figure with a left-aligned `<sub>` caption (`≤ 64` width units, `≤ 4` enumerations): *Index + short title + how to read or one finding*.
4. **5% Project-Adaptive Accent & Humanizer Copy** (`references/humanizer.md`):
   - Reserve 1 restrained dark/light accent pair (`monograph` default: `#e0a96d`/`#9a6700`; optional `instrument` preset: `#ff6b2b`/`#d9480f`) for `≤ 5%` visual area.
   - Strip AI buzzwords, binary clichés, `> 1` collapsed em-dash run per file, and `> 2` inline-code pills per prose paragraph.
5. **Open by Default**: Keep topology plates, curated trees, entrypoint tables, and core explanations visible on page load (or `<details open>`). Reserve closed `<details>` for alternate installs, exhaustive flags, or BibTeX.
6. **Zero-Mockup Evidence**: Every `./assets/readme/*` image must have an entry in `assets/readme/provenance.json`. `masthead.py`, `section_plate.py`, `cartograph.py`, and `cast.py` record provenance automatically; hand-made assets require `provenance.py record`.

## Mandatory Three-Pass Workflow

### Pass 1 — Fingerprint & Static Dependency Probe
1. Run `scripts/probe.py <repo>` to identify manifests, entrypoints, test/dev commands, and repo gene (`cli`, `sdk`, `ml`, `webapp`, `monorepo`).
2. Run `scripts/deps.py <repo> --depth 2 --entry <entrypoint> --spec /tmp/arch.toml` to extract real static imports, cycles, and a draft TOML spec. Prune `/tmp/arch.toml` to `≤ 12` verified nodes.
3. Choose the matching first-screen narrative from `references/archetypes.md` and trim prose to **85–135 lines**.

### Pass 2 — Editorial Masthead, Plates, Evidence & Authoring
1. **Masthead & Section Plates**: Author `assets/readme/hero.toml` and `sections.toml`, then run `scripts/masthead.py` and `scripts/section_plate.py` (`theme = "monograph"` default; `"instrument"` optional).
2. **Topology Plate**: Render `assets/readme/arch-{dark,light}.svg` via `scripts/cartograph.py assets/readme/arch.toml --out assets/readme --stem arch --repo <repo>` (corner registration marks, dot-matrix survey grid, L-bracket nodes, embedded DM Mono WOFF2 subset, legend & `@{sha}` stamp).
3. **Live CLI Replays & Spreads**: Capture real PTY sessions with `scripts/cast.py` for CLI tools, render at most one `@2x` spread via `scripts/browser_stage.py`, and author `README.md` (+ optional `README.en.md` sharing identical `#id` anchors).

### Pass 3 — Legibility, Geometry & 880/480/390 Visual QA (Mandatory)
1. Run the full gate (links, Humanizer, APCA contrast, SVG clipping/overlap/font metrics, provenance, and `880px` / `480px` / `390px` renders):
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
2. **Fix every `ERROR` (exit code 1) and review all `WARN`s**: Inspect `page_dark_880.png`, `page_light_880.png`, `page_dark_390.png`, `squint_dark_480.png`, and `squint_light_480.png`.
3. Re-run `verify_readme.py --stamp`, confirm zero `ERROR`s, and clean `/tmp` scratch files.
