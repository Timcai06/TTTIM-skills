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

A personal atelier of high-craft AI Agent skills built on the open [agentskills.io](https://agentskills.io) specification — maintained once and shared across **Claude Code, Antigravity / Gemini, Codex, and Cursor**. Built around **strict physical & empirical guardrails paired with full creative art-direction freedom**.

<h2 id="catalog">Skill Catalog</h2>

| Skill | Focus &amp; Deliverables | Entrypoints |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | Compiles bilingual Swiss-editorial briefs, benchmark whitepapers, and modeling papers via XeLaTeX + TikZ with 1:1 mm Python vector scientific plots (Pareto fronts, 1:5 topographic contours, ridgeline KDEs, accounting waterfalls) and conservation checks | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md) · [sci_plot.py](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | Art-directs repository homepages from each codebase's native palette and persona — crafting bespoke dual-theme SVGs, live interactive product spreads, and conda/Matplotlib figures (with optional scaffold blocks), gated by 390px/880px optical QA | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md) · [verify_readme.py](./skills/TTT-Readme-skill/scripts/verify_readme.py) |

<h2 id="specimens">Selected Specimens</h2>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill compiled specimen: cover KPIs and flat TikZ routing on left, 1:1 Python 2x2 contour figure and three-line table on right">
    </picture>
  </a>
</p>
<p><sub>Fig. 1 &nbsp;<b>TTT-MonoPDF-skill output</b>. Left sheet pairs cover KPIs and flat TikZ routing; right embeds a 1:1 2×2 contour survey and three-line table.</sub></p>

<p>
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-personas-light.png?v=aa6239ef">
      <img src="./assets/readme/poster-readme-personas.png?v=0cba7c71" width="100%" alt="TTT-Readme-skill three-persona triptych: AI research monograph, native-palette live product timeline, and 45-line UNIX CLI manual">
    </picture>
  </a>
</p>
<p><sub>Fig. 2 &nbsp;<b>TTT-Readme-skill persona adaptation</b>. One optical QA gate adapting across AI papers, live product timelines, and compact CLI manuals.</sub></p>

<h2 id="architecture">Twin Craft Pipelines &amp; Install</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/pipeline-dark.svg?v=40476213">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/pipeline-light.svg?v=5298535e">
    <img src="./assets/readme/pipeline-light.svg?v=5298535e" width="100%" alt="TTTIM-skills single-source distribution and twin craft pipelines: install.sh symlinking four agent runtimes into MonoPDF brass track and Readme pine track">
  </picture>
</p>
<p><sub>Fig. 3 &nbsp;<b>Distribution and twin pipelines</b>. Brass tracks the 1:1 mm XeLaTeX PDF build; pine tracks art-directed README synthesis and optical QA.</sub></p>

```sh
# Install a single skill
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g

# Claude Code plugin marketplace / local symlink workflow
/plugin marketplace add Timcai06/TTTIM-skills
git clone https://github.com/Timcai06/TTTIM-skills.git && cd TTTIM-skills && ./install.sh
```

```text
TTTIM-skills/
├── AGENTS.md · .claude-plugin/marketplace.json · install.sh   # Conventions, plugin manifest & symlink sync
├── assets/readme/                                             # Bespoke SVG builders, @2x spreads & provenance.json
└── skills/
    ├── TTT-MonoPDF-skill/   # SKILL.md · template.tex · scientific-figures.md · sci_plot.py
    └── TTT-Readme-skill/    # SKILL.md · references/{archetypes,visual-spec,humanizer}.md · scripts/*.py
```

<h2 id="runtime">Runtime &amp; Extending</h2>

- **TTT-MonoPDF-skill**: Requires XeLaTeX (MacTeX or TeX Live) and Poppler (`pdftoppm`); vector scientific figures use Python 3 with NumPy, Matplotlib, and SciPy (compatible with `uv run`).
- **TTT-Readme-skill**: Core SVG builders and APCA checks run on Python 3 stdlib + Pillow with bundled SIL OFL font subsets; `browser_stage.py` and `--render-qa` use headless Chrome / Chromium and `pandoc`.
- **Adding skills**: Naming rules (`skills/TTT-<Name>-skill/`) and the 5-step release checklist live in [AGENTS.md](./AGENTS.md).

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.md">中文</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
