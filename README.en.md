<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=e2889b51">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=172e33a0">
    <img src="./assets/readme/hero-light.svg?v=172e33a0" width="100%" alt="TTTIM / SKILLS: Swiss-editorial PDF reports and zero-mockup GitHub README toolchains for coding agents">
  </picture>
</p>

<p><a href="./README.md">中文 ↗</a> · English &nbsp;&nbsp;|&nbsp;&nbsp; <a href="#showcase">01 Specimens</a> · <a href="#architecture">02 Topology</a> · <a href="#quickstart">03 Install</a> · <a href="#catalog">04 Catalog</a> · <a href="#notes">05 Runtime</a> · <a href="./AGENTS.md">AGENTS.md ↗</a></p>

<p><b>My personal collection of reusable AI Agent skills.</b> Maintains Swiss-editorial PDF layouts, static codebase probes, monograph SVG plates, and legibility gates in one repository for Claude Code, Gemini, Codex, and Cursor.</p>

<a id="showcase"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-01-en-dark.svg?v=581cfa24">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-01-en-light.svg?v=3c4ae21e">
    <img src="./assets/readme/sec-01-en-light.svg?v=3c4ae21e" width="100%" alt="01 Selected skills: PLATE I SPECIMENS section header">
  </picture>
</p>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill specimen: cover KPIs and flat TikZ routing paired with a 2x2 Python vector scientific figure and three-line table">
    </picture>
  </a>
</p>
<p>
  <sub>Fig. 1 &nbsp;<b>Editorial PDF output</b>. Left sheet pairs flat TikZ routing with 1:1 2×2 contours and a three-line table on the right.</sub><br>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md"><kbd>View TTT-MonoPDF-skill ↗</kbd></a>
</p>

<p>
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-light.png?v=7d58f151">
      <img src="./assets/readme/poster-readme.png?v=e92d927a" width="100%" alt="TTT-Readme-skill before-and-after diptych: raw internal workspace notes refactored into a curated dual-theme homepage">
    </picture>
  </a>
</p>
<p>
  <sub>Fig. 2 &nbsp;<b>Repository README refactor</b>. Raw maintainer tables on the left become a dual-theme homepage with plain prose on the right.</sub><br>
  <a href="./skills/TTT-Readme-skill/SKILL.md"><kbd>View TTT-Readme-skill ↗</kbd></a>
</p>

<details open>
<summary><kbd>Self-dogfooding</kbd> &nbsp;See how <b>TTTIM-skills</b> evolved from its initial commit (<code>a0a1807</code>)</summary>

<p>
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-self-evolution-light.png?v=20339ca5">
    <img src="./assets/readme/poster-self-evolution.png?v=60e1ce52" width="100%" alt="TTTIM-skills self-refactoring comparison: plain Markdown table and ASCII tree vs. dual-theme hero and one-line install">
  </picture>
</p>
<p>
  <sub>Fig. 3 &nbsp;<b>Self-hosted homepage evolution</b>. Compares initial commit a0a1807 against the dual-theme spreads and one-line install.</sub>
</p>

</details>

<a id="architecture"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-02-en-dark.svg?v=45d2a3db">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-02-en-light.svg?v=03317077">
    <img src="./assets/readme/sec-02-en-light.svg?v=03317077" width="100%" alt="02 Architecture and layout: PLATE II TOPOLOGY section header">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=3e1dea25">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=ba478159">
    <img src="./assets/readme/arch-light.svg?v=ba478159" width="100%" alt="Four agent runtimes share one source: install.sh symlinks local skill dirs feeding MonoPDF and Readme build and QA pipelines">
  </picture>
</p>
<p>
  <sub>Fig. 4 &nbsp;<b>Distribution and build pipelines</b>. Dashed lines write symlinks; amber marks the README pipeline. Source: arch.toml</sub>
</p>

```text
TTTIM-skills/
├── AGENTS.md                          # Contributor rules; CLAUDE.md links here
├── .claude-plugin/marketplace.json    # Claude Code plugin and skill list
├── install.sh                         # Symlink skills into local agent dirs
├── assets/readme/                     # hero/sections/arch specs, SVGs, provenance
└── skills/
    ├── TTT-MonoPDF-skill/
    │   ├── SKILL.md                   # Steps from data to report
    │   ├── references/                # Bilingual LaTeX template and figure spec
    │   └── scripts/sci_plot.py        # Export vectors, previews, evidence
    └── TTT-Readme-skill/
        ├── SKILL.md                   # Art-direction brief, bespoke visuals & QA workflow
        ├── references/                # Opening gambits, native palette guide & copy rules
        ├── assets/fonts/              # Bundled SIL OFL display fonts
        └── scripts/
            ├── probe.py · deps.py · cast.py          # Repo probe, import graph & PTY cast
            ├── browser_stage.py · svgfont.py         # @2x transparent stage & WOFF2 embedding
            ├── masthead · section_plate · cartograph # Optional scaffold blocks (custom palette)
            ├── paper_plot.py · provenance.py         # Scientific plots/tables & provenance ledger
            └── verify_readme.py · qa_*.py            # Optical contrast, geometry & 390/880px QA
```

<a id="quickstart"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-03-en-dark.svg?v=cfad177f">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-03-en-light.svg?v=5666da55">
    <img src="./assets/readme/sec-03-en-light.svg?v=5666da55" width="100%" alt="03 Quick install: PLATE III INSTALL section header">
  </picture>
</p>

```sh
# Install all skills globally across supported coding agents
npx skills add Timcai06/TTTIM-skills -g

# Or install a single skill
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g
```

<details>
<summary><kbd>More options</kbd> &nbsp;Claude Code plugin marketplace &amp; local symlinks</summary>

```sh
# Add as a plugin marketplace inside Claude Code
/plugin marketplace add Timcai06/TTTIM-skills

# Local development: clone and symlink into local agent skill directories
git clone https://github.com/Timcai06/TTTIM-skills.git
cd TTTIM-skills && ./install.sh
```

</details>

<a id="catalog"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-04-en-dark.svg?v=b6dc94fd">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-04-en-light.svg?v=e99e32bf">
    <img src="./assets/readme/sec-04-en-light.svg?v=e99e32bf" width="100%" alt="04 Catalog: PLATE IV CATALOG section header">
  </picture>
</p>

| Skill | What it does | Entrypoints |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | Compiles Swiss-style Chinese/English briefs, benchmark reports, and modeling papers via XeLaTeX with TikZ diagrams, 1:1 mm Python vector plots (including 1:5 topographic contours), and conservation checks | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md)&nbsp;·&nbsp;[SciPlot](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | Excavates each repo's native palette and persona to craft bespoke dual-theme SVGs, live interactive product spreads, and conda/Matplotlib scientific figures (backed by optional scaffold blocks), gated by 390px/880px optical QA and art-director critique | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md)&nbsp;·&nbsp;[Verify](./skills/TTT-Readme-skill/scripts/verify_readme.py) |

<a id="notes"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-05-en-dark.svg?v=a06503ba">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-05-en-light.svg?v=22b598ec">
    <img src="./assets/readme/sec-05-en-light.svg?v=22b598ec" width="100%" alt="05 Prerequisites and notes: PLATE V RUNTIME section header">
  </picture>
</p>

- **PDF &amp; scientific figures**: **TTT-MonoPDF-skill** expects XeLaTeX (MacTeX or TeX Live) and Poppler (`pdftoppm`); quantitative vector figures use Python 3 with NumPy, Matplotlib, and SciPy (or run via `uv run`).
- **Mastheads, plates &amp; QA**: **TTT-Readme-skill** runs on Python 3, Pillow, and local headless Chrome or Chromium for geometry and 390px/880px QA renders. Bundled SIL OFL fonts embed directly, and optional fontTools WOFF2 subsetting runs via `uv`.
- **Contributing**: The local symlink installer targets macOS and Linux. Directory layout and naming rules are documented in [AGENTS.md](./AGENTS.md).

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
