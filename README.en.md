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
  <a href="#quickstart"><kbd>Quick install ↓</kbd></a>
  <a href="#catalog"><kbd>Catalog ↓</kbd></a>
  <a href="./AGENTS.md"><kbd>AGENTS.md ↗</kbd></a>
</p>

<br>

<h1 id="showcase" align="center"><sub><samp>01</samp></sub><br>Selected skills<br><sub>Sample outputs</sub></h1>

<p align="center">
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=0673444d">
      <img src="./assets/readme/poster-monopdf.png?v=2db23e6d" width="100%" alt="TTT-MonoPDF-skill specimen: cover metrics, flat TikZ routing diagram, and three-line benchmark table">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>Monochrome Executive PDFs</b>: Compiles Chinese and English reports in XeLaTeX with flat TikZ diagrams, three-line tables, and page-by-page image checks.</sub><br>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md"><kbd>View TTT-MonoPDF-skill ↗</kbd></a>
</p>

<br>

<p align="center">
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-light.png?v=83894d45">
      <img src="./assets/readme/poster-readme.png?v=e5ad7be7" width="100%" alt="TTT-Readme-skill before-and-after comparison: real GitHub Markdown renders of a desensitized web monorepo and TTTIM-skills">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>GitHub Repository README Refactoring</b>: Turns raw maintainer notes and directory trees into clear repository homepages with transparent headers, dual-theme panels, and plain copy.</sub><br>
  <a href="./skills/TTT-Readme-skill/SKILL.md"><kbd>View TTT-Readme-skill ↗</kbd></a>
</p>

<br>

<h1 id="quickstart" align="center"><sub><samp>02</samp></sub><br>Quick install<br><sub>One-command setup</sub></h1>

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

<h1 id="catalog" align="center"><sub><samp>03</samp></sub><br>Catalog<br><sub>Included skills</sub></h1>

| Skill | What it does | Entrypoints |
| :--- | :--- | :--- |
| **TTT-MonoPDF-skill** | Generates monochrome Swiss-style Chinese and English executive briefs, proposals, and architecture PDFs via XeLaTeX with mandatory page raster checks | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md) · [Template](./skills/TTT-MonoPDF-skill/references/template.tex) |
| **TTT-Readme-skill** | Designs and refactors bilingual GitHub READMEs using bundled OFL fonts, baseline-locked exhibition panels, and Humanizer copy validation | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md) · [Panel Script](./skills/TTT-Readme-skill/scripts/editorial_panel.py) |

<br>

<h1 id="notes" align="center"><sub><samp>04</samp></sub><br>Prerequisites &amp; notes<br><sub>Runtime requirements</sub></h1>

- **PDF compilation**: **TTT-MonoPDF-skill** expects XeLaTeX (MacTeX or TeX Live), Poppler (`pdftoppm`), and macOS system fonts (PingFang SC and Helvetica Neue).
- **Panel composer**: **TTT-Readme-skill** runs on Python 3 and Pillow. The three SIL OFL typefaces used by the panel generator are included inside the skill folder.
- **Contributing**: The local symlink installer targets macOS and Linux. Directory layout and naming rules are documented in [AGENTS.md](./AGENTS.md).

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
