<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=a14bd0d6">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=60405528">
    <img src="./assets/readme/hero-light.svg?v=60405528" width="100%" alt="TTTIM / SKILLS: 面向主流编码 Agent 的瑞士编辑风 PDF 排版与零伪造仓库 README 技能库">
  </picture>
</p>

<p>中文 · <a href="./README.en.md">English ↗</a> &nbsp;&nbsp;|&nbsp;&nbsp; <a href="#showcase">01 样张</a> · <a href="#architecture">02 架构</a> · <a href="#quickstart">03 安装</a> · <a href="#catalog">04 目录</a> · <a href="#notes">05 环境</a> · <a href="./AGENTS.md">规范 ↗</a></p>

<p><b>我日常在用的个人 Agent 技能库。</b> 把汇报 PDF 排版、仓库静态取证、专著级刊头版图与可读性门禁维护在同一套目录中，安装一次即可在四端编码 Agent 直接调用。</p>

<a id="showcase"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-01-dark.svg?v=420af2c6">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-01-light.svg?v=294f5a1e">
    <img src="./assets/readme/sec-01-light.svg?v=294f5a1e" width="100%" alt="01 实际产出预览：MonoPDF 与 Readme 技能实测样张版块眉板">
  </picture>
</p>

<p>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-monopdf-light.png?v=2eaf30a6">
      <img src="./assets/readme/poster-monopdf.png?v=45b281b2" width="100%" alt="TTT-MonoPDF-skill 编译样张：左页封面与扁平 TikZ 路由图，右页 1:1 Python 科研矢量复合图与三线表">
    </picture>
  </a>
</p>
<p>
  <sub>图 1　<b>瑞士风科研报告 PDF</b>。左页排布扁平 TikZ 路由，右页 1:1 嵌入 2×2 等高线矢量图与三线表。</sub><br>
  <a href="./skills/TTT-MonoPDF-skill/SKILL.md"><kbd>查看 TTT-MonoPDF-skill ↗</kbd></a>
</p>

<p>
  <a href="./skills/TTT-Readme-skill/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-readme-light.png?v=7d58f151">
      <img src="./assets/readme/poster-readme.png?v=e92d927a" width="100%" alt="TTT-Readme-skill 重构前后对比：原始工作区协作说明与重构后双主题首页对照">
    </picture>
  </a>
</p>
<p>
  <sub>图 2　<b>仓库 README 重构对照</b>。左栏为原始维护笔记表，右栏整理为双主题透明头图与平实首页。</sub><br>
  <a href="./skills/TTT-Readme-skill/SKILL.md"><kbd>查看 TTT-Readme-skill ↗</kbd></a>
</p>

<details open>
<summary><kbd>本仓自举对比</kbd> &nbsp;查看 <b>TTTIM-skills</b> 从初始纯文本版（<code>a0a1807</code>）到画册版的演进</summary>

<p>
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/poster-self-evolution-light.png?v=20339ca5">
    <img src="./assets/readme/poster-self-evolution.png?v=60e1ce52" width="100%" alt="TTTIM-skills 仓库自身演进对比：初始纯文本表格与目录树重构为双主题头图与一行安装入口">
  </picture>
</p>
<p>
  <sub>图 3　<b>本仓首页自举演进</b>。对比初始纯文本提交 a0a1807 与双主题透明展板及单行安装入口。</sub>
</p>

</details>

<a id="architecture"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-02-dark.svg?v=8c8e9722">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-02-light.svg?v=7aaabe49">
    <img src="./assets/readme/sec-02-light.svg?v=7aaabe49" width="100%" alt="02 架构与目录结构：仓库分发与双构建链路版块眉板">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=f1ede086">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=eb48371a">
    <img src="./assets/readme/arch-light.svg?v=eb48371a" width="100%" alt="四端 Agent 共用仓库技能：install.sh 软链目录，驱动 MonoPDF 与 Readme 两条构建与门禁链路">
  </picture>
</p>
<p>
  <sub>图 4　<b>分发与双构建链路</b>。虚线表示软链写入四端目录，琥珀色标出 README 取证与门禁路径。来源：arch.toml + 源码核对</sub>
</p>

```text
TTTIM-skills/
├── AGENTS.md                          # 开发约定，CLAUDE.md 指向此文件
├── .claude-plugin/marketplace.json    # Claude Code 插件与技能清单
├── install.sh                         # 软链技能到本机 Agent 目录
├── assets/readme/                     # hero/sections/arch 规格、SVG 与 provenance.json
└── skills/
    ├── TTT-MonoPDF-skill/
    │   ├── SKILL.md                   # 从数据到报告的执行步骤
    │   ├── references/                # 排版底稿与科研制图规范
    │   └── scripts/sci_plot.py        # 导出 1:1 矢量图、预览与校验记录
    └── TTT-Readme-skill/
        ├── SKILL.md                   # 读仓取证与 README 编排工作流
        ├── references/                # 视觉规范、仓库基因骨架与去套话规则
        ├── assets/fonts/              # 内置 SIL OFL 开源字体
        └── scripts/
            ├── probe.py · deps.py · cast.py          # 指纹、依赖图与终端回放
            ├── masthead.py · section_plate.py        # 刊头与章节眉板（含 paper 预设）
            ├── cartograph.py · paper_plot.py         # 测绘拓扑、Pareto/消融与学术表
            └── verify_readme.py · qa_*.py            # 文案、几何与 390px 门禁
```

<a id="quickstart"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-03-dark.svg?v=26bb875d">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-03-light.svg?v=58628980">
    <img src="./assets/readme/sec-03-light.svg?v=58628980" width="100%" alt="03 快速安装：单行安装与本机软链同步版块眉板">
  </picture>
</p>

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

<a id="catalog"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-04-dark.svg?v=c2cc269d">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-04-light.svg?v=3cf30d48">
    <img src="./assets/readme/sec-04-light.svg?v=3cf30d48" width="100%" alt="04 技能目录：仓库内置技能清单与入口版块眉板">
  </picture>
</p>

| 技能 | 做什么 | 入口 |
| :--- | :--- | :--- |
| **TTT&#8209;MonoPDF&#8209;skill** | 用 XeLaTeX 编译瑞士编辑风汇报、白皮书与建模报告 PDF，内置扁平 TikZ 架构图、1:1 毫米级 Python 科研矢量图（含 1:5 测绘等高图）与算术守恒校验 | [技能说明](./skills/TTT-MonoPDF-skill/SKILL.md)&nbsp;·&nbsp;[绘图](./skills/TTT-MonoPDF-skill/scripts/sci_plot.py) |
| **TTT&#8209;Readme&#8209;skill** | 先用 probe/deps/cast 采集仓库真实依赖与终端回放，经 masthead/section_plate/cartograph/paper_plot 生成专著与顶会论文风双主题 SVG 及学术结果表（兼容本地 conda 科研绘图导出），再过 390px/880px 可读性与去 AI 味门禁 | [技能说明](./skills/TTT-Readme-skill/SKILL.md)&nbsp;·&nbsp;[制图](./skills/TTT-Readme-skill/scripts/cartograph.py) |

<a id="notes"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-05-dark.svg?v=6eef677b">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-05-light.svg?v=7f4e55ee">
    <img src="./assets/readme/sec-05-light.svg?v=7f4e55ee" width="100%" alt="05 运行前提与说明：本地依赖与贡献规范版块眉板">
  </picture>
</p>

- **PDF 与科研绘图环境**：使用 **TTT-MonoPDF-skill** 需要本机装好 XeLaTeX（MacTeX 或 TeX Live）与 Poppler（提供 `pdftoppm`）；生成定量科研矢量图依赖 Python 3 与 NumPy、Matplotlib、SciPy（也可通过 `uv run` 运行）。
- **刊头、版图与门禁环境**：**TTT-Readme-skill** 基于 Python 3、Pillow 及本机 Chrome / Chromium 无头渲染运行；内置的 3 款 SIL OFL 字体可直接嵌入，需要裁剪 WOFF2 子集时可通过 `uv` 可选调用 `fontTools`。
- **新增与修改**：本机同步脚本面向 macOS 和 Linux；往仓库里增改技能的目录约定见 [开发规范](./AGENTS.md)。

<hr>
<p align="center"><sub>TTTIM-skills &nbsp;·&nbsp; <a href="./README.en.md">English</a> &nbsp;·&nbsp; <a href="./AGENTS.md">AGENTS.md</a></sub></p>
