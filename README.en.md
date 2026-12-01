<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=99e230ee">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=3d43a40a">
    <img src="./assets/readme/hero-light.svg?v=3d43a40a" width="100%" alt="TTTIM / skills: Reusable PDF report and GitHub README workflows for coding agents">
  </picture>
</p>

<p>
  <a href="./README.md"><kbd>中文 ↗</kbd></a> · <kbd>English</kbd>
</p>

<p>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent_Skills-Open_Spec-24292f?style=flat-square" alt="Agent Skills Open Spec"></a>
  <img src="https://img.shields.io/badge/Claude_Code-24292f?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Gemini_·_Codex_·_Cursor-24292f?style=flat-square" alt="Gemini, Codex, and Cursor">
</p>

<p>
  <b>My personal collection of reusable AI Agent skills.</b><br>
  <sub>Layout scripts, evidence probes, open-source fonts, and verification gates for executive PDFs and GitHub READMEs, maintained in one repo for Claude Code, Gemini, Codex, and Cursor.</sub>
</p>

<p>
  <a href="#showcase"><kbd>Showcase ↓</kbd></a>
  <a href="#architecture"><kbd>Architecture ↓</kbd></a>
  <a href="#quickstart"><kbd>Quick install ↓</kbd></a>
  <a href="#catalog"><kbd>Catalog ↓</kbd></a>
  <a href="./AGENTS.md"><kbd>AGENTS.md ↗</kbd></a>
</p>

<h2 id="showcase">Selected skills</h2>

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

<h2 id="architecture">Architecture &amp; layout</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=a82c5897">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=e8649083">
    <img src="./assets/readme/arch-light.svg?v=e8649083" width="100%" alt="Four agent runtimes share one source: install.sh symlinks local skill dirs feeding MonoPDF and Readme build and QA pipelines">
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
├── assets/readme/                     # Headers, spreads, arch.toml, provenance
└── skills/
    ├── TTT-MonoPDF-skill/
    │   ├── SKILL.md                   # Steps from data to report
    │   ├── references/                # Bilingual LaTeX template and figure spec
    │   └── scripts/sci_plot.py        # Export vectors, previews, evidence
    └── TTT-Readme-skill/
        ├── SKILL.md                   # Evidence-first README workflow
        ├── references/                # Page skeletons, visual spec, copy rules
        ├── assets/fonts/              # Bundled SIL OFL display fonts
        └── scripts/
            ├── probe.py · deps.py · cast.py     # Probe, import graph, PTY cast
            ├── cartograph.py · browser_stage.py # Declarative SVG and spreads
            └── verify_readme.py · qa_*.py       # Copy, geometry, 390px QA
```

<h2 id="quickstart">Quick install</h2>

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

<h2 id="catalog">Catalog</h2>

| Skill | What it does | Entrypoints |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | Compiles Swiss-style Chinese/English briefs, benchmark reports, and modeling papers via XeLaTeX with TikZ diagrams, 1:1 mm Python vector plots (including 1:5 topographic contours), and conservation checks | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md)&nbsp;·&nbsp;[SciPlot](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | Captures import graphs and PTY terminal replays via probe, deps, and cast, draws font-embedded dual-theme diagrams with cartograph, and gates 390px/880px legibility and Humanizer copy | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md)&nbsp;·&nbsp;[Cartograph](./skills/TTT-Readme-skill/scripts/cartograph.py) |

<h2 id="notes">Prerequisites &amp; notes</h2>

- **PDF &amp; scientific figures**: **TTT-MonoPDF-skill** expects XeLaTeX (MacTeX or TeX Live) and Poppler (`pdftoppm`); quantitative vector figures use Python 3 with NumPy, Matplotlib, and SciPy (or run via `uv run`).
- **Evidence, diagrams &amp; QA**: **TTT-Readme-skill** runs on Python 3, Pillow, and local headless Chrome or Chromium for geometry and 390px/880px QA renders. Bundled SIL OFL fonts embed directly, and optional fontTools WOFF2 subsetting runs via `uv`.
- **Contributing**: The local symlink installer targets macOS and Linux. Directory layout and naming rules are documented in [AGENTS.md](./AGENTS.md).

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
