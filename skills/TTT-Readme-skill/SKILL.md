---
name: TTT-Readme-skill
description: Create or refactor clean, Swiss-editorial GitHub READMEs (README.md and optional README.en.md) that capture real evidence (terminal replays, import graphs), build font-embedded dual-theme diagrams, and gate legibility at 390px/480px/880px with Humanizer copy checks. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Swiss-Editorial GitHub README (`TTT-Readme-skill`)

Design calm, left-aligned, human-crafted GitHub READMEs whose visuals sit naturally on GitHub's dark and light surfaces, prove real execution, and stay legible on mobile.

## Non-Negotiable Visual & Copy Laws

1. **Same-Polarity Surface & One Elevated Object**:
   - Never mix dark and light slabs inside one image. Hero/architecture SVGs and exhibition PNGs use a **transparent outer root/canvas** (`rgba(0,0,0,0)`).
   - Allow at most **one** elevated spread (`scripts/browser_stage.py` `@2x` RGBA with `1px` specular rim and shadow) per page; keep all other diagrams and visuals flat.
2. **Left-Aligned Swiss Grid & Zero Box-in-Box**:
   - Center only the hero (and optional minimal footer); keep `<h2>` section heads, badges, navigation, captions, and tables **left-aligned** (`≤ 40%` centered blocks).
   - **Never repeat the same skeleton consecutively** (`references/visual-spec.md`), and **ban Droste nested boxes**.
3. **90/10 Canvas Discipline & Caption Grammar**:
   - Keep text on posters under 10%, with **zero construction meta-notes** (`DESENSITIZED`, `AUTHENTIC RENDER`, `EXAMPLE`, `仅供示意`).
   - Pair every non-hero figure with a left-aligned `<sub>` caption (`≤ 64` width units, `≤ 4` enumerations): *Index + short title + how to read or one finding*.
4. **5% Project-Adaptive Accent & Humanizer Copy** (`references/humanizer.md`):
   - Neutralize header badges to a single dark slate (`24292f`); reserve 1 restrained dark/light accent pair for visuals (`≤ 5%` area).
   - Strip AI buzzwords, binary clichés, `> 1` collapsed em-dash run per file, and `> 2` inline-code pills per prose paragraph.
5. **Open by Default**: Keep architecture maps, curated trees, entrypoint tables, and core explanations visible on page load (or `<details open>`). Reserve closed `<details>` for alternate installs, exhaustive flags, or BibTeX.
6. **Zero-Mockup Evidence**: Every `./assets/readme/*` image must have an entry in `assets/readme/provenance.json`. `cartograph.py` and `cast.py` record provenance automatically; hand-authored assets require `provenance.py record`. Never invent UIs or unverified nodes.

## Mandatory Three-Pass Workflow

### Pass 1 — Fingerprint & Static Dependency Probe
1. Run `scripts/probe.py <repo>` to identify manifests, entrypoints, test/dev commands, and repo gene (`cli`, `sdk`, `ml`, `webapp`, `monorepo`).
2. Run `scripts/deps.py <repo> --depth 2 --entry <entrypoint> --spec /tmp/arch.toml` to extract real static imports, cycles, and a draft TOML spec. Prune `/tmp/arch.toml` to `≤ 12` verified nodes and human labels.
3. Choose the matching first-screen narrative from `references/archetypes.md`, select distinct visual skeletons, and trim prose to **85–135 lines**.

### Pass 2 — Evidence Capture, Diagrams & Authoring
1. **Architecture SVGs** (`assets/readme/arch-dark.svg` & `arch-light.svg`): Render via `scripts/cartograph.py <spec.toml> --out assets/readme --stem arch --repo <repo>` (embeds DM Mono WOFF2 subset, legend, and `source · ... @{sha}`; `arch_diagram.py` is legacy).
2. **Live CLI Replays** (for CLI/tooling repos): Capture real PTY sessions with `scripts/cast.py --cmd "..." --cwd <repo> --out assets/readme --name cast --repo <repo>`.
3. **Exhibition Spreads & Hero**: Render at most one `@2x` spread via `scripts/browser_stage.py`, craft transparent `hero-{dark,light}.svg` (`eyebrow ≥ 13.5px`, `subtitle 16px`), record hand-authored/legacy assets with `provenance.py record`, and author `README.md` (+ optional `README.en.md` sharing identical `#id` anchors).

### Pass 3 — Legibility, Geometry & 880/480/390 Visual QA (Mandatory)
1. Run the full gate (checks links, Humanizer rules, APCA contrast, SVG geometry/clipping/overlap, provenance, and `880px` / `480px` / `390px` renders):
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
2. **Fix every `ERROR` (exit code 1) and review all `WARN`s**: Inspect `/tmp/readme_qa/page_dark_880.png`, `page_light_880.png`, `page_dark_390.png`, `squint_dark_480.png`, and `squint_light_480.png` directly (or via an isolated read-only subagent with only those PNGs).
3. Re-run `verify_readme.py --stamp`, confirm zero `ERROR`s, and clean `/tmp` scratch files.
