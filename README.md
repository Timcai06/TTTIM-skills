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

遵循 [agentskills.io](https://agentskills.io) 开放规范维护的个人 AI Agent 技能集，一次安装即可在 **Claude Code、Antigravity / Gemini、Codex、Cursor** 四端直接调用。核心原则是 **守住物理可读性与真实数据红线，把造型与叙事裁量权交还给具体任务**。

<h2 id="catalog">技能目录</h2>

| 技能 | 核心能力 | 入口 |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | XeLaTeX 瑞士风 PDF · 1:1 科研矢量图 | [SKILL.md](./skills/TTT-MonoPDF-skill/SKILL.md) · [sci_plot.py](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | 主创艺术指导 README · 390/880px 门禁 | [SKILL.md](./skills/TTT-Readme-skill/SKILL.md) · [verify_readme.py](./skills/TTT-Readme-skill/scripts/verify_readme.py) |

<h2 id="specimens">样张展陈</h2>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill 实编样张：左页封面与扁平 TikZ 路由图，右页 1:1 Python 2x2 等高线矢量复合图与三线表">
    </picture>
  </a>
</p>
<p><sub>图 1　<b>TTT-MonoPDF-skill 编译样张</b>。左页排布标题指标与扁平 TikZ 路由，右页 1:1 嵌入 2×2 等高线矢量图与三线表。</sub></p>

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
# 单技能安装 / Claude Code 插件市场
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g
/plugin marketplace add Timcai06/TTTIM-skills

# 本机克隆开发并软链至四端 Agent 目录
git clone https://github.com/Timcai06/TTTIM-skills.git
cd TTTIM-skills && ./install.sh
```

<h2 id="runtime">结构索引与运行环境</h2>

- **分发与规范**：[AGENTS.md](./AGENTS.md)（命名与五步发布清单）、[.claude-plugin/marketplace.json](./.claude-plugin/marketplace.json) 与 [install.sh](./install.sh)。
- **技能源码**：[skills/TTT-MonoPDF-skill](./skills/TTT-MonoPDF-skill/SKILL.md)（XeLaTeX + Poppler `pdftoppm` + Python 科研绘图栈）与 [skills/TTT-Readme-skill](./skills/TTT-Readme-skill/SKILL.md)（Python 3 + Pillow + 无头 Chrome + `pandoc`）。
- **本仓视觉资产**：[assets/readme/](./assets/readme/) 存放定制 SVG 生成脚本、双主题展板与真实来源账本 `provenance.json`。

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
