<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=ac4d3b85">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=d0737b89">
    <img src="./assets/readme/hero-light.svg?v=d0737b89" width="100%" alt="TTTIM / skills: 面向主流编码 Agent 的 PDF 排版与仓库 README 技能库">
  </picture>
</p>

<p align="center">
  <kbd>中文</kbd> · <a href="./README.en.md"><kbd>English ↗</kbd></a>
</p>

<p align="center">
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent_Skills-Open_Spec-9a6700?style=flat-square" alt="Agent Skills Open Spec"></a>
  <img src="https://img.shields.io/badge/Claude_Code-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Gemini_·_Codex_·_Cursor-24292f?style=flat-square" alt="Gemini, Codex, and Cursor">
</p>

<p align="center">
  <b>我日常在用的个人 Agent 技能库。</b><br>
  <sub>把做汇报 PDF 和写项目 README 的排版脚本、字体与检查步骤放在一起维护，装一次就能在常用的编码 Agent 里直接调用。</sub>
</p>

<p align="center">
  <a href="#showcase"><kbd>效果预览 ↓</kbd></a>
  <a href="#architecture"><kbd>仓库架构 ↓</kbd></a>
  <a href="#quickstart"><kbd>快速安装 ↓</kbd></a>
  <a href="#catalog"><kbd>技能目录 ↓</kbd></a>
  <a href="./AGENTS.md"><kbd>开发规范 ↗</kbd></a>
</p>

<br>

<h1 id="showcase" align="center"><sub><samp>01</samp></sub><br>实际产出预览<br><sub>Selected skills</sub></h1>

<p align="center">
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill 编译样张：封面指标与扁平 TikZ 路由图，配合 Python 导出的 2x2 科研矢量复合图与三线表">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>瑞士编辑风报告与 1:1 毫米级科研图表 PDF</b>：左页用扁平 TikZ 排布快慢双通道路由，右页按 1:1 物理尺寸嵌入 Python 导出的 2×2 科研矢量图（含 21 层 1:5 计曲线测绘等高图、示坡短刻度与可行域准星）及三线表。</sub><br>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md"><kbd>查看 TTT-MonoPDF-skill ↗</kbd></a>
</p>

<br>

<p align="center">
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-light.png?v=7d58f151">
      <img src="./assets/readme/poster-readme.png?v=e92d927a" width="100%" alt="TTT-Readme-skill 重构前后对比：前端工作区原始协作说明与重构后双主题展示首页的中轴对照">
    </picture>
  </a>
</p>
<p align="center">
  <sub><b>项目仓库 README 重构前后对比</b>：把面向内部维护者的目录说明表，整理成带透明头图、同色系主舞台与平实文案的仓库首页。</sub><br>
  <a href="./skills/TTT-Readme-skill/SKILL.md"><kbd>查看 TTT-Readme-skill ↗</kbd></a>
</p>

<details open>
<summary><kbd>本仓自举对比</kbd> &nbsp;查看 <b>TTTIM-skills</b> 从初始纯文本版（<code>a0a1807</code>）到当前画册版的演进</summary>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-self-evolution-light.png?v=20339ca5">
    <img src="./assets/readme/poster-self-evolution.png?v=60e1ce52" width="100%" alt="TTTIM-skills 仓库自身演进对比：初始纯文本表格与目录树重构为双主题透明头图与一行安装入口">
  </picture>
</p>

</details>

<br>

<h1 id="architecture" align="center"><sub><samp>02</samp></sub><br>架构与目录结构<br><sub>Architecture &amp; layout</sub></h1>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=bc1b7cbe">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=724ad131">
    <img src="./assets/readme/arch-light.svg?v=724ad131" width="100%" alt="四种 Agent 共用一套技能文件：MonoPDF 编译并预检 PDF 与科研图表，Readme 扫描仓库生成透明展板与架构图">
  </picture>
</p>

```text
TTTIM-skills/
├── AGENTS.md                          # 开发约定，CLAUDE.md 指向此文件
├── .claude-plugin/marketplace.json    # Claude Code 插件与技能清单
├── install.sh                         # 把技能软链到本机 Agent 目录
├── assets/readme/                     # 首页的头图、样张与架构图
└── skills/
    ├── TTT-MonoPDF-skill/
    │   ├── SKILL.md                   # 从数据到报告的步骤
    │   ├── references/template.tex    # 双语报告的排版底稿
    │   ├── references/scientific-figures.md  # 图幅、等高线与数值校验规则
    │   └── scripts/sci_plot.py        # 导出矢量图、预览和校验记录
    └── TTT-Readme-skill/
        ├── SKILL.md                   # 从仓库内容选取展示素材
        ├── references/                # 页面结构、展板布局与用词规范
        ├── assets/fonts/              # 展板所用字体及 OFL 许可证
        └── scripts/
            ├── arch_diagram.py        # 绘制双主题架构 SVG
            ├── browser_stage.py       # 用 Chromium 合成透明展板
            ├── editorial_panel.py     # 不用浏览器时用 Pillow 排版
            └── verify_readme.py       # 检查链接、文案和深浅色预览
```

<h1 id="quickstart" align="center"><sub><samp>03</samp></sub><br>快速安装<br><sub>Quick install</sub></h1>

```sh
# 全局安装仓库内全部技能（支持主流编码 Agent）
npx skills add Timcai06/TTTIM-skills -g

# 或只安装其中一个技能
npx skills add Timcai06/TTTIM-skills --skill TTT-Readme-skill -g
```

<details>
<summary><kbd>更多方式</kbd> &nbsp;Claude Code 插件市场与本机软链同步</summary>

```sh
# 在 Claude Code 中添加插件市场源
/plugin marketplace add Timcai06/TTTIM-skills

# 本机开发修改：克隆后软链到本地各 Agent 技能目录
git clone https://github.com/Timcai06/TTTIM-skills.git
cd TTTIM-skills && ./install.sh
```

</details>

<br>

<h1 id="catalog" align="center"><sub><samp>04</samp></sub><br>技能目录<br><sub>Catalog</sub></h1>

| 技能 | 做什么 | 入口 |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | 用 XeLaTeX 编译瑞士编辑风汇报、白皮书与建模报告 PDF，内置扁平 TikZ 架构图、1:1 毫米级 Python 科研矢量图（含 1:5 测绘等高图）与算术守恒校验 | [技能说明](./skills/TTT-MonoPDF-skill/SKILL.md)&nbsp;·&nbsp;[绘图](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | 先扫描代码仓提炼双主题透明架构图与职责树，配合 `@2x` 透明画布展板、开源字体与去 AI 味校验编写中英双语仓库首页 | [技能说明](./skills/TTT-Readme-skill/SKILL.md)&nbsp;·&nbsp;[脚本](./skills/TTT-Readme-skill/scripts/browser_stage.py) |

<br>

<h1 id="notes" align="center"><sub><samp>05</samp></sub><br>运行前提与说明<br><sub>Prerequisites &amp; notes</sub></h1>

- **PDF 与科研绘图环境**：使用 **TTT-MonoPDF-skill** 需要本机装好 XeLaTeX（MacTeX 或 TeX Live）与 Poppler（提供 `pdftoppm`）；生成定量科研矢量图依赖 Python 3 与 NumPy、Matplotlib、SciPy（也可直接用 `uv run` 自动拉取运行）。
- **展板渲染环境**：**TTT-Readme-skill** 的展板合成与检查脚本基于 Python 3、Pillow 及本机 Chrome / Chromium 无头渲染运行；所需的 3 款 SIL OFL 开源字体已经放在技能目录内，不需要另外安装。
- **新增与修改**：本机同步脚本面向 macOS 和 Linux；往仓库里增改技能的目录约定见 [开发规范](./AGENTS.md)。

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
