<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=eeda2e70">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=14054df1">
    <img src="./assets/readme/hero-light.svg?v=14054df1" width="100%" alt="TTTIM / SKILLS: Craft-obsessed AI agent skills for 1:1 mm XeLaTeX PDF reports and bespoke GitHub READMEs">
  </picture>
</p>

<p><a href="./README.md">中文 ↗</a> · English &nbsp;&nbsp;|&nbsp;&nbsp; <a href="#catalog">Catalog</a> · <a href="#specimens">Specimens</a> · <a href="#architecture">Pipelines</a> · <a href="#runtime">Runtime</a> · <a href="./AGENTS.md">AGENTS.md ↗</a></p>

```sh
npx skills add Timcai06/TTTIM-skills -g
```

A personal atelier of high-craft AI Agent skills built on [agentskills.io](https://agentskills.io) — maintained once and shared across **Claude Code, Antigravity / Gemini, Codex, and Cursor**. Built around **strict physical & empirical guardrails paired with full creative art-direction freedom**.

<h2 id="catalog">Skill Catalog</h2>

| Skill | Core Focus | Entrypoints |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | XeLaTeX Swiss PDF · 1:1 scientific plots | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md) · [sci_plot.py](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | Art-directed READMEs · 390/880px QA | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md) · [verify_readme.py](./skills/TTT-Readme-skill/scripts/verify_readme.py) |

<h2 id="specimens">Selected Specimens</h2>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill compiled specimen: cover KPIs and flat TikZ routing on left, 1:1 Python 2x2 contour figure and three-line table on right">
    </picture>
  </a>
</p>
<p><sub>Fig. 1 &nbsp;<b>TTT-MonoPDF-skill</b>. Cover KPIs &amp; TikZ routing (left) with a 1:1 2×2 contour survey (right).</sub></p>

<p>
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-personas-light.png?v=aa6239ef">
      <img src="./assets/readme/poster-readme-personas.png?v=0cba7c71" width="100%" alt="TTT-Readme-skill three-persona triptych: AI research monograph, native-palette live product timeline, and 45-line UNIX CLI manual">
    </picture>
  </a>
</p>
<p><sub>Fig. 2 &nbsp;<b>TTT-Readme-skill personas</b>. Adapts across AI papers, live timelines, and CLI manuals.</sub></p>

<h2 id="architecture">Twin Craft Pipelines &amp; Install</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/pipeline-dark.svg?v=40476213">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/pipeline-light.svg?v=5298535e">
    <img src="./assets/readme/pipeline-light.svg?v=5298535e" width="100%" alt="TTTIM-skills single-source distribution and twin craft pipelines: install.sh symlinking four agent runtimes into MonoPDF brass track and Readme pine track">
  </picture>
</p>
<p><sub>Fig. 3 &nbsp;<b>Twin craft pipelines</b>. Brass builds 1:1 mm PDFs; pine drives art-directed READMEs and QA.</sub></p>

```sh
# Install one skill / Claude Code marketplace
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g
/plugin marketplace add Timcai06/TTTIM-skills

# Local development symlink sync
git clone https://github.com/Timcai06/TTTIM-skills.git
cd TTTIM-skills && ./install.sh
```

<h2 id="runtime">Layout &amp; Runtime</h2>

- **Distribution &amp; rules**: [AGENTS.md](./AGENTS.md) (naming and 5-step release checklist), [.claude-plugin/marketplace.json](./.claude-plugin/marketplace.json), and [install.sh](./install.sh).
- **Skill sources**: [skills/TTT-MonoPDF-skill](./skills/TTT-MonoPDF-skill/SKILL.md) (XeLaTeX + Poppler `pdftoppm` + Python scientific stack) and [skills/TTT-Readme-skill](./skills/TTT-Readme-skill/SKILL.md) (Python 3 + Pillow + headless Chrome + `pandoc`).
- **Studio assets**: [assets/readme/](./assets/readme/) stores bespoke SVG builders, dual-theme spreads, and `provenance.json`.

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
