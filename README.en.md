<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=ac4d3b85">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=d0737b89">
    <img src="./assets/readme/hero-light.svg?v=d0737b89" width="100%" alt="TTTIM / skills: Reusable PDF report and GitHub README workflows for coding agents">
  </picture>
</p>

<p align="center">
  <a href="./README.md"><kbd>中文 ↗</kbd></a> · <kbd>English</kbd>
</p>

<p align="center">
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent_Skills-Open_Spec-9a6700?style=flat-square" alt="Agent Skills Open Spec"></a>
  <img src="https://img.shields.io/badge/Claude_Code-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Gemini_·_Codex_·_Cursor-24292f?style=flat-square" alt="Gemini, Codex, and Cursor">
</p>

<p align="center">
  <b>My personal collection of reusable AI Agent skills.</b><br>
  <sub>Layout scripts, open-source fonts, and verification checks for executive PDFs and GitHub READMEs, maintained in one repo for Claude Code, Gemini, Codex, and Cursor.</sub>
</p>

<p align="center">
  <a href="#showcase"><kbd>Showcase ↓</kbd></a>
  <a href="#architecture"><kbd>Architecture ↓</kbd></a>
  <a href="#quickstart"><kbd>Quick install ↓</kbd></a>
  <a href="#catalog"><kbd>Catalog ↓</kbd></a>
  <a href="./AGENTS.md"><kbd>AGENTS.md ↗</kbd></a>
</p>

<br>

<h1 id="showcase" align="center"><sub><samp>01</samp></sub><br>Selected skills<br><sub>Sample outputs</sub></h1>

<p align="center">
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill specimen: cover KPIs and flat TikZ routing paired with a 2x2 Python vector scientific figure and three-line table">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>Executive Briefs &amp; 1:1 mm Scientific Figure PDFs</b>: Pairs flat TikZ routing diagrams on the left sheet with 1:1 natural-scale Python 2×2 vector plots on the right (including 21-level 1:5 topographic contours, downhill hachures, and a feasible-envelope reticle) plus a three-line table.</sub><br>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md"><kbd>View TTT-MonoPDF-skill ↗</kbd></a>
</p>

<br>

<p align="center">
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-light.png?v=7d58f151">
      <img src="./assets/readme/poster-readme.png?v=e92d927a" width="100%" alt="TTT-Readme-skill before-and-after diptych: raw internal workspace notes refactored into a curated dual-theme homepage">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>GitHub Repository README Refactoring</b>: Turns raw maintainer notes and directory tables into clear repository homepages with transparent headers, dual-theme stages, and plain copy.</sub><br>
  <a href="./skills/TTT-Readme-skill/SKILL.md"><kbd>View TTT-Readme-skill ↗</kbd></a>
</p>

<details open>
<summary><kbd>Self-dogfooding</kbd> &nbsp;See how <b>TTTIM-skills</b> evolved from its initial commit (<code>a0a1807</code>)</summary>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-self-evolution-light.png?v=20339ca5">
    <img src="./assets/readme/poster-self-evolution.png?v=60e1ce52" width="100%" alt="TTTIM-skills self-refactoring comparison: plain Markdown table and ASCII tree vs. dual-theme hero and one-line install">
  </picture>
</p>

</details>

<br>

<h1 id="architecture" align="center"><sub><samp>02</samp></sub><br>Architecture &amp; layout<br><sub>Source and build paths</sub></h1>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=bc1b7cbe">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=724ad131">
    <img src="./assets/readme/arch-light.svg?v=724ad131" width="100%" alt="Four agent runtimes share one source: MonoPDF builds and preflights PDF pages and scientific figures, while Readme inspects the repo to render spreads and architecture maps">
  </picture>
</p>

```text
TTTIM-skills/
├── AGENTS.md                          # Contributor rules; CLAUDE.md links here
├── .claude-plugin/marketplace.json    # Claude Code plugin and skill list
├── install.sh                         # Link skills into local agent directories
├── assets/readme/                     # Headers, specimens and architecture SVGs
└── skills/
    ├── TTT-MonoPDF-skill/
    │   ├── SKILL.md                   # Steps from data to report
    │   ├── references/template.tex    # Bilingual report template
    │   ├── references/scientific-figures.md  # Figure sizes, contours and checks
    │   └── scripts/sci_plot.py        # Export vectors, previews and evidence files
    └── TTT-Readme-skill/
        ├── SKILL.md                   # Choose what to show from the repository
        ├── references/                # Page structures, layouts and copy rules
        ├── assets/fonts/              # Display fonts and their OFL licenses
        └── scripts/
            ├── arch_diagram.py        # Draw architecture SVGs for both themes
            ├── browser_stage.py       # Composite transparent spreads in Chromium
            ├── editorial_panel.py     # Lay out panels in Pillow without a browser
            └── verify_readme.py       # Check links, copy and dark/light previews
```

<h1 id="quickstart" align="center"><sub><samp>03</samp></sub><br>Quick install<br><sub>One-command setup</sub></h1>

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

<br>

<h1 id="catalog" align="center"><sub><samp>04</samp></sub><br>Catalog<br><sub>Included skills</sub></h1>

| Skill | What it does | Entrypoints |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | Compiles Swiss-style Chinese/English briefs, benchmark reports, and modeling papers via XeLaTeX with TikZ diagrams, 1:1 mm Python vector plots (including 1:5 topographic contours), and conservation checks | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md)&nbsp;·&nbsp;[SciPlot](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | Inspects codebases first to build open dual-theme architecture SVGs and curated trees, paired with `@2x` transparent browser spreads, OFL fonts, and Humanizer copy checks | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md)&nbsp;·&nbsp;[Scripts](./skills/TTT-Readme-skill/scripts/browser_stage.py) |

<br>

<h1 id="notes" align="center"><sub><samp>05</samp></sub><br>Prerequisites &amp; notes<br><sub>Runtime requirements</sub></h1>

- **PDF &amp; scientific figures**: **TTT-MonoPDF-skill** expects XeLaTeX (MacTeX or TeX Live) and Poppler (`pdftoppm`); quantitative vector figures use Python 3 with NumPy, Matplotlib, and SciPy (or run directly via `uv run`).
- **Panel composer**: **TTT-Readme-skill** runs on Python 3, Pillow, and local headless Chrome or Chromium for `@2x` transparent spread rendering. The three SIL OFL typefaces used by the spreads are bundled inside the skill folder.
- **Contributing**: The local symlink installer targets macOS and Linux. Directory layout and naming rules are documented in [AGENTS.md](./AGENTS.md).

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
