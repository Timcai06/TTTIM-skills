# README Archetype Skeletons (`TTT-Readme-skill` v8)

Target **85–135 lines** for project repositories. Choose the first screen from `probe.py` + `deps.py` evidence. Keep method/topology plates, quantitative figures, curated trees, and core explanations visible on the page or inside `<details open>`. Only alternate installs, exhaustive CLI flags, or BibTeX may start closed.

---

## Repo-Gene First Screens (Choose One)

1. **AI Paper / Algorithm / Modeling Repo** (`theme = "paper"`)
   - **First screen**: Double-rule Paper Masthead (`masthead.py`, `theme = "paper"`) → 1-line inline nav → 3–4 sentence **Abstract** (*Problem → Bottleneck → Method → Verified Result*) → **Fig. 1 Teaser / Quantitative Survey** (local conda/Matplotlib dual-theme export or `paper_plot.py`) + **Table 1 Main Results** (`paper_plot.py table`).
   - **Reading order**: Abstract & Fig. 1 → `§ 02` Method Plate (`cartograph.py`, edge tensor labels) → `§ 03` Benchmarks & Ablations (`paper_plot.py` + conda plots) → `§ 04` Reproduction Card & Quick Start → `§ 05` Codebase Map & BibTeX (closed `<details>`).
   - **Evidence scripts**: `deps.py` + `cartograph.py` (`theme = "paper"`) + `paper_plot.py` (`pareto`/`bars`/`table`) + local conda plotting scripts recorded via `provenance.py`.

2. **CLI / Terminal Tool** (`theme = "monograph"` or `"instrument"`)
   - **First screen**: Masthead SVG → 1-line inline nav → transparent dual-theme terminal replay SVG (`cast.py`, ending with `exit <code> · <duration>`).
   - **Reading order**: Masthead → terminal replay → 1-line install → command tree (`bus` plate) → minimal config.
   - **Evidence script**: `scripts/cast.py --cmd "..." --out assets/readme --name cast --repo .`

3. **SDK / Protocol Library**
   - **First screen**: Minimal runnable code snippet paired alongside wire/protocol topology.
   - **Reading order**: Type/API signature → strata/bus topology plate → error semantics table → compatibility matrix.
   - **Evidence script**: `scripts/deps.py` + `scripts/cartograph.py`.

4. **Full-Stack Web / Desktop Product**
   - **First screen**: Dark/light real product screenshots cropped `1.3×` onto key workflows with numbered callout leaders explained in captions.
   - **Reading order**: Workflow summary → annotated task crops → system strata plate → self-host / deploy commands.
   - **Evidence script**: `scripts/browser_stage.py` (`@2x` transparent loupe).

5. **Multi-Package Monorepo**
   - **First screen**: Strata package plate (`core → adapters → apps`) with `volume` proportional to LOC and hatched `external` layers, paired with an "I want to… → install package" routing table.
   - **Reading order**: Package routing table → strata dependency plate → workspace dev/test commands.
   - **Evidence script**: `scripts/deps.py --spec` + `scripts/cartograph.py`.

---

## Skeleton A — Top-Tier AI Paper / Research Artifact (`theme = "paper"`)

````markdown
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="<Paper Title>: <One-line method and quantitative summary>">
  </picture>
</p>

<p><a href="#overview">§ 01 Overview</a> · <a href="#method">§ 02 Method</a> · <a href="#results">§ 03 Results</a> · <a href="#reproduce">§ 04 Reproduce</a> · <a href="#appendix">§ 05 Appendix &amp; Citation</a></p>

<p><b>Abstract.</b> <Sentence 1: concrete problem &amp; setting.> <Sentence 2: structural bottleneck of prior baselines.> <Sentence 3: core mechanism introduced in this repo.> <Sentence 4: verified empirical gain with exact dataset/metric scope.></p>

<a id="overview"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-01-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-01-light.svg">
    <img src="./assets/readme/sec-01-light.svg" width="100%" alt="01 Overview and teaser: SECTION I OVERVIEW header">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/fig1-teaser-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/fig1-teaser-light.png">
    <img src="./assets/readme/fig1-teaser-light.png" width="100%" alt="<Describe real quantitative survey or qualitative teaser generated from repo data>">
  </picture>
</p>
<p><sub>Fig. 1 &nbsp;<b>Method teaser &amp; empirical trade-off</b>. One sentence on how to read the axes or panels and the primary verified conclusion. Source: scripts/eval.py</sub></p>

<a id="method"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-02-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-02-light.svg">
    <img src="./assets/readme/sec-02-light.svg" width="100%" alt="02 Method and architecture: SECTION II METHOD header">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg">
    <img src="./assets/readme/arch-light.svg" width="100%" alt="<Describe tensor/data flow across modules and frozen/external boundaries>">
  </picture>
</p>
<p><sub>Fig. 2 &nbsp;<b>System architecture</b>. Solid paths denote forward flow; hatched blocks denote frozen external backbones. Source: arch.toml</sub></p>

<a id="results"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-03-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-03-light.svg">
    <img src="./assets/readme/sec-03-light.svg" width="100%" alt="03 Empirical results: SECTION III BENCHMARKS header">
  </picture>
</p>

<!-- Generated via: python3 scripts/paper_plot.py table results.json -->
| Method | Metric A ↑ | Latency (ms) ↓ |
| :--- | ---: | ---: |
| Baseline | *88.4 ± 0.5* | 42.1 |
| **Ours** | **94.6 ± 0.2** | **14.8** |

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/ablation-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/ablation-light.svg">
    <img src="./assets/readme/ablation-light.svg" width="100%" alt="<Describe ablation deltas and error bars across components>">
  </picture>
</p>
<p><sub>Fig. 3 &nbsp;<b>Component ablation</b>. Error bars indicate ±1 std across seeds; amber marks full model. Source: eval/ablation.json</sub></p>

<a id="reproduce"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-04-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-04-light.svg">
    <img src="./assets/readme/sec-04-light.svg" width="100%" alt="04 Reproduction and quick start: SECTION IV REPRODUCE header">
  </picture>
</p>

```sh
conda env create -f environment.yml && conda activate <env>
python scripts/eval.py --config configs/main.yaml --seed 42
```

<a id="appendix"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-05-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-05-light.svg">
    <img src="./assets/readme/sec-05-light.svg" width="100%" alt="05 Codebase map and citation: SECTION V APPENDIX header">
  </picture>
</p>

<details>
<summary><kbd>BibTeX</kbd> &nbsp;Citation entry</summary>

```bibtex
@article{author2026title,
  title={...},
  author={...},
  year={2026}
}
```

</details>
````

---

## Skeleton B — Editorial Monograph (`theme = "monograph"`, Tools / Collections / Engines)

- **Opening**: Centered Monograph Masthead SVG (`masthead.py`) → 1-line inline nav → 1-sentence calm summary.
- **Sections**: `<a id="..."></a>` + transparent `sec-*.svg` plates (`section_plate.py`) → real specimen spread or `cast.py` replay → `cartograph.py` Plate Mode topology + curated `10–22` line tree → 1-command install → catalog table → honest runtime boundaries.

---

## Skeleton C — Profile / Portfolio Repo

- **Opening**: Monograph Masthead SVG + single inline link bar + concise bilingual bio.
- **Featured work (`sec-*.svg`)**: 1–2 flagship projects with `1800px` transparent spreads (`browser_stage.py`) and left-aligned `图 N`/`Fig. N` captions; secondary projects in a 2-column `<table>`.
- **QA**: Auto-stamp `?v=<sha8>`, keep `≤ 40%` centered blocks, and verify `390px`/`480px`/`880px` renders.
