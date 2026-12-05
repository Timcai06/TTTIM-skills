# Opening Gambits & Narrative Pacing (`TTT-Readme-skill`)

This reference is a **menu of compositional ideas, NOT copy-paste templates**. Remix, hybridize, or invent a fresh layout that fits the repository's genuine personality and scale. Never give a 3D creative web app, a kernel CLI, and a mathematical paper the exact same skeleton.

---

## Six Distinct Opening Gambits (Screen 1)

1. **The Live Exhibition Stage** *(Best for 3D web experiences, design tools, creative apps, flagship UIs)*
   - **Opener**: Lead directly with a dramatic `@2x` full-bleed showcase poster or overlapping dual-sheet live state spread (`browser_stage.py`), paired with a crisp typographic title/tagline and minimal inline navigation. Skip heavy boxed mastheads if the product's own visual craft *is* the hero.
   - **Critical rule**: Drive the live UI into its most electric signature view (e.g., bitemporal version timeline, active shader valley, live node graph) — never a generic settings table or empty state.

2. **The Research Monograph / AI Paper** *(Best for ML models, algorithms, benchmarks, mathematical modeling)*
   - **Opener**: Journal-style double-hairline header (`masthead.py` `paper` or custom typographic header) → 3–4 sentence **Abstract** (*Problem → Bottleneck → Core Mechanism → Verified Gain*) → **Fig. 1 Method/Quantitative Teaser** (multi-panel conda/Matplotlib export or bespoke mechanism diagram) + **Table 1 Empirical Results** (`↑`/`↓`, **bold** best, *italic* runner-up).
   - **Pacing**: Abstract & Teaser → Mechanism / Equation Intuition → Ablations & Failure Modes → 3-line Reproduction → BibTeX (`<details>`).

3. **The Live Terminal Oscilloscope** *(Best for CLIs, compilers, profilers, DevOps tools)*
   - **Opener**: Punchy one-line positioning + 1-line install command (`brew` / `cargo` / `uvx`) + real animated/static PTY terminal replay (`cast.py`) showing actual sub-second execution and output.
   - **Pacing**: Install & Replay → Command / Flag Routing Table or Bus Diagram → Real Config Snippet. A focused CLI can be complete and unforgettable in **40–70 lines**.

4. **The Split Protocol / SDK Contract** *(Best for SDKs, RPC frameworks, zero-dep libraries, agent skills)*
   - **Opener**: Tight 6–10 line idiomatic code snippet showing the "aha!" API ergonomics right next to (or right above) a bespoke wire/dataflow diagram showing what happens under the hood.
   - **Pacing**: Ergonomic API → Under-the-Hood Invariants / State Machine → Edge-Case & Error Semantics Table.

5. **The Bespoke Mechanism Dissection** *(Best for engines, databases, schedulers, novel data structures)*
   - **Opener**: A custom-crafted dual-theme SVG anatomy diagram (e.g., memory layout, ring buffer, G0 gate + state decay curve, compiler passes) with numbered callouts `① ② ③` unpacked in 3 crisp bullets below.
   - **Pacing**: Visual Anatomy → Throughput / Latency Evidence → Quick Verification → Module Map.

6. **The Curated Anthology / Studio Index** *(Best for multi-package monorepos, plugin suites, skill collections)*
   - **Opener**: Editorial index header + visual capability matrix or "I want to… → Jump to module" routing table + live specimen gallery showing real outputs produced by the collection.
   - **Pacing**: Routing Table → Visual Specimen Proof → One-Command Install & Sync → Authoring Contract.

---

## Editorial Pacing Principles

- **Vary Visual Density**: Never stack three identical box-and-arrow SVGs or three plain Markdown tables back-to-back. Alternate mediums: *Live Spread → Prose Bullets → Bespoke Anatomy SVG → Quantitative Table/Plot → Copy-Paste Code Block*.
- **Section Headers Are a Choice**: You may use custom SVG section plates (`section_plate.py`), clean Markdown `##` headings with subtle kickers, or typographic numbering — choose whichever matches the repo's tone.
- **Bilingual Parity (When Requested or Pre-existing)**: Keep `README.md` and `README.en.md` matched in section `#id` anchors and empirical claims, written idiomatically in each language rather than stiff word-for-word translation.

---

## Catalogs, Module Indexes & Directory Trees (Anti-Spreadsheet Guide)

Markdown tables and ASCII trees are the #1 place an art-directed README suddenly loses its polish:
- **2–4 Flagship Skills or Modules**: Prefer a **borderless numbered editorial list** (bold title + one crisp phrase + direct links) or a **single-line short-cell timetable** (`≤ 18` CJK / `≤ 36` Latin chars per cell). Never cram 50-word descriptions into a narrow middle cell (`qa_typography.check_table_bloat` warns above `36` width units).
- **5+ Packages or Flags**: Use a lean 2-column routing table (`Goal / Module` → `Short phrase · link`), keeping every row 1 line tall on desktop.
- **Directory Layouts**: Prefer a **grouped 3–5 bullet path index** or a **bespoke topology SVG** over wide `├── path/  # long trailing comment` code blocks that overflow 390px mobile screens. If an ASCII tree is genuinely helpful, drop long inline `#` comments and keep lines `≤ 48` chars.
