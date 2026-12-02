<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=eeda2e70">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=14054df1">
    <img src="./assets/readme/hero-light.svg?v=14054df1" width="100%" alt="TTTIM / SKILLS: 面向主流编码 Agent 的瑞士编辑风 XeLaTeX PDF 与定制艺术指导 GitHub README 技能工坊">
  </picture>
</p>

<p>中文 · <a href="./README.en.md">English ↗</a> &nbsp;&nbsp;|&nbsp;&nbsp; <a href="#catalog">技能目录</a> · <a href="#specimens">样张展陈</a> · <a href="#architecture">双轨管线</a> · <a href="#runtime">运行环境</a> · <a href="./AGENTS.md">开发规范 ↗</a></p>

```sh
npx skills add Timcai06/TTTIM-skills -g
```

遵循 [agentskills.io](https://agentskills.io) 开放规范维护的个人高工艺 AI Agent 技能集，一次安装即可在 **Claude Code、Antigravity / Gemini、Codex、Cursor** 四端直接调用。核心理念是 **守住客观物理与真实数据红线，把造型与叙事裁量权交还给具体任务**。

<h2 id="catalog">技能目录</h2>

| 技能 | 核心定位与产出 | 入口 |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | 用 XeLaTeX + TikZ 编译中英双语汇报、评测白皮书与数学建模论文 PDF，配齐 1:1 毫米级 Python 科研矢量复合图（Pareto 前沿、1:5 等高测绘图、山脊核密度、闭合瀑布图）与账目守恒校验 | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md) · [sci_plot.py](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | 以主创艺术总监视角先提取仓库原生色板与气质立意，优先定制专属双主题 SVG、实机高光状态展板与本地 conda/Matplotlib 科研图（辅以可选刊头/拓扑/跑分表积木），再过 390px/880px 光学可读性与艺术自审门禁 | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md) · [verify_readme.py](./skills/TTT-Readme-skill/scripts/verify_readme.py) |

<h2 id="specimens">样张展陈</h2>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill 实编样张：左页封面与扁平 TikZ 路由图，右页 1:1 Python 2x2 等高线矢量复合图与三线表">
    </picture>
  </a>
</p>
<p><sub>图 1　<b>TTT-MonoPDF-skill 编译样张</b>。左页排布标题指标与扁平 TikZ 路由，右页 1:1 无缩放嵌入 2×2 等高线矢量图与三线表。</sub></p>

<p>
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-personas-light.png?v=aa6239ef">
      <img src="./assets/readme/poster-readme-personas.png?v=0cba7c71" width="100%" alt="TTT-Readme-skill 三种定制人格对照展板：顶刊 AI 论文风、原生色板实机产品时间线、45 行极简 UNIX CLI 手册">
    </picture>
  </a>
</p>
<p><sub>图 2　<b>TTT-Readme-skill 千仓千面展板</b>。同一套物理门禁下，随仓库基因演化为顶刊论文、实机交互舞台或极简 CLI 手册。</sub></p>

<h2 id="architecture">双轨管线与安装</h2>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/pipeline-dark.svg?v=40476213">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/pipeline-light.svg?v=5298535e">
    <img src="./assets/readme/pipeline-light.svg?v=5298535e" width="100%" alt="TTTIM-skills 单源分发与双轨工艺管线：install.sh 软链至四端 Agent，分别驱动黄铜色 MonoPDF 管线与松石绿 Readme 管线">
  </picture>
</p>
<p><sub>图 3　<b>单源分发与双轨工艺管线</b>。黄铜轨对应 1:1 mm 科研 PDF 编译链，松石绿轨对应艺术定调与多视口 README 门禁。</sub></p>

```sh
# 仅安装单个技能
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g

# Claude Code 插件市场源 / 本机克隆软链开发
/plugin marketplace add Timcai06/TTTIM-skills
git clone https://github.com/Timcai06/TTTIM-skills.git && cd TTTIM-skills && ./install.sh
```

```text
TTTIM-skills/
├── AGENTS.md · .claude-plugin/marketplace.json · install.sh   # 规范、插件清单与四端软链脚本
├── assets/readme/                                             # 本仓定制 SVG 生成器、双主题展板与 provenance.json
└── skills/
    ├── TTT-MonoPDF-skill/   # SKILL.md · template.tex · scientific-figures.md · sci_plot.py
    └── TTT-Readme-skill/    # SKILL.md · references/{archetypes,visual-spec,humanizer}.md · scripts/*.py
```

<h2 id="runtime">运行环境与扩展</h2>

- **TTT-MonoPDF-skill**：依赖 XeLaTeX（MacTeX / TeX Live）与 Poppler（`pdftoppm` 逐页巡检）；科研矢量图脚本使用 Python 3 + NumPy / Matplotlib / SciPy（支持 `uv run`）。
- **TTT-Readme-skill**：核心制图与 APCA 排版检查仅需 Python 3 标准库 + Pillow（内置 SIL OFL 开源字体子集）；`browser_stage.py` 与 `--render-qa` 调用本机无头 Chrome / Chromium 与 `pandoc`。
- **新增技能**：目录命名（`skills/TTT-<Name>-skill/`）与五步发布检查清单详见 [AGENTS.md](./AGENTS.md)。

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
