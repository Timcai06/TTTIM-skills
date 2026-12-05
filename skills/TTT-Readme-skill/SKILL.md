---
name: TTT-Readme-skill
description: Art-direct and engineer distinctive, high-craft GitHub READMEs (README.md and optional README.en.md) tailored to each repository's native identity — spanning bespoke dual-theme SVGs, live interactive product spreads, scientific paper figures (conda/Matplotlib or paper_plot.py), terminal replays, and 390px/880px optical QA gates. Use when the user asks to write, redesign, polish, or bilingualize a GitHub repository README or profile README. Do NOT use for internal API specs, changelogs, ADRs, or one-paragraph quick notes.
---

# Bespoke Art-Directed GitHub README (`TTT-Readme-skill`)

Act as a **Principal Art Director & Visual Engineer**, not a template filler. Every repository has its own temperament, domain physics, and native aesthetic DNA; your job is to excavate what makes *this* project unforgettable and craft a GitHub homepage that could belong to no other codebase.

## Four Non-Negotiable Guardrails (Physics & Honesty Only)

1. **Same-Polarity Transparent Surfaces**: Visuals must sit natively on GitHub Dark (`#0d1117`), Dark Dimmed (`#22272e`), and Light (`#ffffff`) — zero glaring white Matplotlib bricks on dark pages, zero pitch-black slabs on light pages. Keep outer SVG/PNG canvases transparent (`rgba(0,0,0,0)`) and pair `<picture>` dark/light variants whenever contrast or tone requires it.
2. **Zero-Mockup Evidence & Strict Privacy**: Every benchmark number, CLI output, module edge, and screenshot must come from real code or live execution, recorded in `assets/readme/provenance.json` (`provenance.py`). Never leak private IPs, domains, or credentials, and never print meta-labels (`仅供示意`, `EXAMPLE`, `PLACEHOLDER`) onto artwork.
3. **Optical Legibility & Clean Geometry**: Zero overlapping or clipped SVG text, desktop text `≥ 9px`, mobile (`358px`) effective text `≥ 5.5px` (target `≥ 6.5px`), and APCA contrast `|Lc| ≥ 30` (target `≥ 45`).
4. **Humanizer Prose & Zero Badge Walls** (`references/humanizer.md`): Write crisp, concrete engineering or academic prose. Ban AI hype words (`赋能`, `打造`, `delve`, `seamless`, `game-changer`), binary clichés (`not just X, but Y`), and rows of `> 5` plastic `shields.io` badges.

---

## Creative Studio Workflow

### Phase 1 — Excavate Repo DNA & Set a Bespoke Design Brief
Inspect the codebase (`scripts/probe.py`, `scripts/deps.py`), run real tests/demos, and examine existing UI styles (`tokens.css`, shaders, themes), plots, or mathematical formulations. Formulate an explicit **Design Brief** before authoring:
- **Editorial Persona**: Choose or invent a distinct voice — *Nature / Distill* research paper, *Awwwards* 3D/product exhibition, *Teenage Engineering* instrument sheet, *Stripe* protocol guide, or razor-sharp 45-line UNIX manual. **Never stamp two different repos with the same face.**
- **Native Palette & Visual Motif**: Extract colors and graphic motifs (contours, timelines, waveforms, state graphs, tensor shapes) from the repo itself (`accent_dark` / `accent_light`), falling back to preset palettes (`references/visual-spec.md`) only when the repo has no visual identity.
- **The 2-Second Hero Moment**: Decide what single visual on screen 1 immediately proves the repo's signature superpower.
- **Organic Length & Rhythm**: Let scope dictate length (40 lines for a micro-CLI; 100–160 lines for a full-stack platform or paper) and alternate visual mediums across scroll (`references/archetypes.md`).

### Phase 2 — Craft Signature Visuals First (Bespoke Over Boilerplate)
Prioritize **1–2 custom-crafted signature visuals** tailored to the repo's core mechanism:
- **Live Interactive Product Spreads**: Launch real web/desktop apps and **drive them into their most compelling state** (e.g., populated bitemporal timelines, active node graphs, live 3D scenes, real diffs — never login walls or dull CRUD lists) before capturing `@2x` compositions (`scripts/browser_stage.py` or Playwright/Chrome).
- **Bespoke SVG & HTML/Canvas Illustrations**: Hand-author custom dual-theme SVGs (use `scripts/svgfont.py` to subset-embed WOFF2 fonts so custom typography renders identically everywhere) or render rich HTML/CSS/SVG layouts via `scripts/browser_stage.py`.
- **Native Conda / Python Scientific Figures**: When an AI/modeling repo has real data or Matplotlib/SciPy scripts, run them in the local conda/Python env to export transparent dual-theme multi-panel figures (Pareto fronts, contours, KDEs, ablations; `references/visual-spec.md` §4).
- **Optional Accelerator Kit (Use Sparingly, Never as a Mandatory Checklist)**:
  `scripts/masthead.py`, `scripts/section_plate.py`, `scripts/cartograph.py`, `scripts/paper_plot.py`, and `scripts/cast.py` are optional time-savers (all accept custom `accent_dark` / `accent_light` brand overrides). Use only the pieces that elevate your Design Brief; skip any script when a full-bleed showcase, bespoke diagram, or native Markdown heading is stronger.
- **Anti-Spreadsheet Catalogs & Clean Directory Maps**: Never stuff long paragraphs into Markdown table cells (they collapse into cramped grey grids on desktop and vertical sausages on 390px mobile — keep table cells short and scannable, `≤ 18` CJK / `≤ 36` Latin chars, or use borderless numbered editorial lists for 2–4 flagship items). Replace wide `├── ... # long comment` ASCII tree boxes with concise grouped lists or bespoke diagrams (if a tree is needed, keep lines `≤ 48` chars).

### Phase 3 — Physics Gate & Art-Director Critique (Mandatory)
1. Run the objective physics & provenance gate:
   ```bash
   python3 "<skill-dir>/scripts/verify_readme.py" "<target-repo>" --stamp --render-qa /tmp/readme_qa
   ```
2. Resolve every `ERROR` and review `WARN`s, then **visually inspect `page_dark_880.png`, `page_light_880.png`, and `page_dark_390.png` as an Art Director**:
   - **Distinctiveness**: Cover the repo title — could this README be mistaken for another project's template? If yes, redesign the hero or signature diagram.
   - **Feature Magnetism**: Does every screenshot and diagram spotlight the project's coolest, hardest-won capability rather than generic plumbing? If any visual feels flat or routine, upgrade it and re-verify before finishing.
