# README Archetype Skeletons (`TTT-Readme-skill` v7)

Target **85–135 lines** for project repositories. Choose the first screen from `probe.py` + `deps.py` evidence. Keep topology plates, trees, module tables, and core explanations visible on the page or inside `<details open>`. Only alternate installs, exhaustive CLI flags, or BibTeX may start closed.

---

## Repo-Gene First Screens (Choose One)

1. **CLI / Terminal Tool**
   - **First screen**: Monograph/Instrument Masthead SVG → 1-line inline nav → transparent dual-theme terminal replay SVG (`cast.py`, ending with `exit <code> · <duration>`).
   - **Reading order**: Masthead → terminal replay → 1-line install → command tree (`bus` plate) → minimal config.
   - **Evidence script**: `scripts/cast.py --cmd "..." --out assets/readme --name cast --repo .`

2. **SDK / Protocol Library**
   - **First screen**: Minimal runnable code snippet paired alongside wire/protocol topology.
   - **Reading order**: Type/API signature → strata/bus topology plate → error semantics table → compatibility matrix.
   - **Evidence script**: `scripts/deps.py` + `scripts/cartograph.py`.

3. **AI Algorithm / Paper Reproduction**
   - **First screen**: Real qualitative teaser (input → method → output) immediately followed by a compact results table (bold best, `± std`, baseline citations).
   - **Reading order**: Headline result → evidence table → reproduction card (`commit`, `seed`, hardware, runtime) → 1-command run → BibTeX in closed `<details>`.
   - **Evidence script**: `scripts/provenance.py record` tying teaser/metrics back to evaluation outputs.

4. **Full-Stack Web / Desktop Product**
   - **First screen**: Dark/light real product screenshots cropped `1.3×` onto key workflows with numbered callout leaders explained in captions.
   - **Reading order**: Workflow summary → annotated task crops → system strata plate → self-host / deploy commands.
   - **Evidence script**: `scripts/browser_stage.py` (`@2x` transparent loupe; dedicated Playwright automation planned).

5. **Multi-Package Monorepo**
   - **First screen**: Strata package plate (`core → adapters → apps`) with `volume` proportional to LOC and hatched `external` layers, paired with an "I want to… → install package" routing table.
   - **Reading order**: Package routing table → strata dependency plate → workspace dev/test commands.
   - **Evidence script**: `scripts/deps.py --spec` + `scripts/cartograph.py`.

---

## Editorial Monograph Skeleton (v7 Default)

````markdown
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="<Project>: <One-line visual and functional summary>">
  </picture>
</p>

<p>中文 · <a href="./README.en.md">English ↗</a> &nbsp;&nbsp;|&nbsp;&nbsp; <a href="#showcase">01 样张</a> · <a href="#architecture">02 架构</a> · <a href="#quickstart">03 安装</a> · <a href="#catalog">04 目录</a> · <a href="./AGENTS.md">规范 ↗</a></p>

<p><b><One crisp sentence stating what this project gives the user.></b> <One calm sentence on scope or runtime—zero backticks.></p>

<a id="showcase"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-01-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-01-light.svg">
    <img src="./assets/readme/sec-01-light.svg" width="100%" alt="01 实际产出预览 — PLATE I SPECIMENS">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-main-light.png">
    <img src="./assets/readme/poster-main.png" width="100%" alt="<Describe the real screens or output shown>">
  </picture>
</p>
<p><sub>图 1　<b>短标题</b>。一句读法或结论。</sub></p>

<a id="architecture"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-02-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-02-light.svg">
    <img src="./assets/readme/sec-02-light.svg" width="100%" alt="02 架构与目录结构 — PLATE II TOPOLOGY">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg">
    <img src="./assets/readme/arch-light.svg" width="100%" alt="<Describe verified flow across modules>">
  </picture>
</p>
<p><sub>图 2　<b>模块拓扑</b>。实线表示调用，虚线表示写入。来源：arch.toml + 源码核对</sub></p>

<a id="quickstart"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-03-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-03-light.svg">
    <img src="./assets/readme/sec-03-light.svg" width="100%" alt="03 快速安装 — PLATE III INSTALL">
  </picture>
</p>

```sh
<1-to-3 primary user commands>
```

<hr>
<p align="center"><sub><Project Name> &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
````

---

## Profile / Portfolio Repo

- **Opening**: Monograph Masthead SVG + single inline link bar + concise bilingual bio.
- **Featured work (`sec-*.svg`)**: 1–2 flagship projects with `1800px` transparent spreads (`browser_stage.py`) and left-aligned `图 N`/`Fig. N` captions; secondary projects in a 2-column `<table>`.
- **QA**: Auto-stamp `?v=<sha8>`, keep `≤ 40%` centered blocks, and verify `390px`/`480px`/`880px` renders.
