# README Archetype Skeletons (`TTT-Readme-skill` v6)

Target **85–135 lines** for project repositories. Choose the first screen from `probe.py` + `deps.py` evidence, not from habit. Keep diagrams, topology spreads, trees, module tables, and core explanations visible on the page or inside `<details open>`. Only alternate installs, exhaustive CLI flags, or BibTeX may start closed.

---

## Repo-Gene First Screens (Choose One)

1. **CLI / Terminal Tool**
   - **First screen**: Hero SVG → 1-sentence value claim → transparent dual-theme terminal replay SVG (no window chrome, ending with `exit <code> · <duration>`).
   - **Reading order**: Value claim → terminal replay → 1-line install → command tree (`bus` diagram) → minimal config.
   - **Evidence script**: `scripts/cast.py --cmd "..." --out assets/readme --name cast --repo .`

2. **SDK / Protocol Library**
   - **First screen**: Minimal runnable code snippet paired alongside what it produces on the wire (request/frame flow or sequence topology).
   - **Reading order**: Type/API signature → sequence/protocol diagram → error semantics table → compatibility matrix.
   - **Evidence script**: `scripts/deps.py` + `scripts/cartograph.py` (`strata` or `bus`).

3. **AI Algorithm / Paper Reproduction**
   - **First screen**: Real qualitative teaser (input → method → output) immediately followed by a compact results table (bold best, `± std`, baseline citations).
   - **Reading order**: Headline result → evidence table → reproduction card (`commit`, `seed`, hardware, runtime) → 1-command run → BibTeX in closed `<details>`.
   - **Evidence script**: `scripts/provenance.py record` tying teaser/metrics back to evaluation outputs.

4. **Full-Stack Web / Desktop Product**
   - **First screen**: Dark/light real product screenshots cropped `1.3×` onto key workflows with numbered callout leaders (`①②③`) explained in the margin/caption.
   - **Reading order**: Primary workflow sentence → annotated task crops → system strata diagram → self-host / deploy commands.
   - **Evidence script**: `scripts/browser_stage.py` (`@2x` transparent loupe; dedicated Playwright screenshot automation is planned future work).

5. **Multi-Package Monorepo**
   - **First screen**: Layered package map (`core → adapters → apps`) with `volume` proportional to LOC and hatched `external` layers, paired with an "I want to… → install package" routing table.
   - **Reading order**: Package routing table → strata dependency map → workspace dev/test commands.
   - **Evidence script**: `scripts/deps.py --spec` + `scripts/cartograph.py`.

---

## Left-Aligned Editorial Skeleton (Showcase / Engine)

````markdown
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="<Project>: <One-line visual and functional summary>">
  </picture>
</p>

<p>
  <kbd>中文</kbd> · <a href="./README.en.md"><kbd>English ↗</kbd></a>
</p>

<p>
  <!-- 2–4 single-color neutral badges (24292f); zero rainbow walls -->
  <img src="https://img.shields.io/badge/<Name>-24292f?style=flat-square&logo=<slug>&logoColor=white" alt="<Name>">
</p>

<p>
  <b><One crisp sentence stating what this project gives the user.></b><br>
  <sub><One calm sentence on scope or runtime—zero backticks.></sub>
</p>

<p>
  <a href="#showcase"><kbd>Preview ↓</kbd></a>
  <a href="#architecture"><kbd>Architecture ↓</kbd></a>
  <a href="#quickstart"><kbd>Quick start ↓</kbd></a>
  <a href="#catalog"><kbd>Catalog ↓</kbd></a>
</p>

<h2 id="showcase">Preview</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-main-light.png">
    <img src="./assets/readme/poster-main.png" width="100%" alt="<Describe the real screens or output shown>">
  </picture>
</p>
<p>
  <sub>Fig. 1 &nbsp;<b>Short title</b>. One sentence explaining how to read the visual or what it proves.</sub>
</p>

<h2 id="architecture">Architecture &amp; layout</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg">
    <img src="./assets/readme/arch-light.svg" width="100%" alt="<Describe verified flow across modules>">
  </picture>
</p>
<p>
  <sub>Fig. 2 &nbsp;<b>Module topology</b>. Solid lines show calls; dashed lines write files. Source: arch.toml</sub>
</p>

<h2 id="quickstart">Quick start</h2>

```sh
<1-to-3 primary user commands>
```

<details>
<summary><kbd>More options</kbd> &nbsp;<Local dev, single-item install, or Docker></summary>

```sh
<secondary commands>
```

</details>

<h2 id="catalog">Catalog</h2>

| Name | Output &amp; scope | Entry |
| :--- | :--- | :--- |
| **<Item 1>** | <Plain-language summary> | [Details](./path/to/item1) |

<h2 id="notes">Prerequisites &amp; boundaries</h2>

- **<Runtime requirement>**: <Only prerequisites that affect users running the tool.>
- **<Honest boundary>**: <What is demo-only, OS-specific, or not yet live.>

<hr>
<p align="center"><sub><Project Name> &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">Contributing</a></sub></p>
````

---

## Profile / Portfolio Repo

- **Opening**: Centered Hero SVG + left-aligned neutral badges + concise bilingual bio + optional workspace illustration.
- **Featured work (`<h2>`)**: 1–2 flagship projects with `1800px` transparent exhibition panels (`browser_stage.py`) and left-aligned `Fig. N` captions; secondary work in a 2-column `<table>`.
- **QA**: Auto-stamp `?v=<sha8>`, keep `≤ 40%` centered blocks, and verify `390px`/`480px`/`880px` renders.
