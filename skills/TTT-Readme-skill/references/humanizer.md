# Humanizer Rules for GitHub READMEs (`TTT-Readme-skill`)

Adapted from `blader/humanizer` (Wikipedia *Signs of AI Writing*) and `humanizer-zh` for technical repositories, SVG banners, and exhibition captions.

## 1. Core Principle: Plain Engineer Voice

Write like an engineer explaining a repository to a sharp colleague:
- Say **what goes in, what runs, and what comes out**.
- Keep uncertainty and limits intact—never upgrade a local prototype or reference script into a "production platform."
- Prefer concrete verbs (*compiles, links, checks, renders, caches*) over abstract nouns and adjectives.

## 2. Banned AI Buzzwords (`verify_readme.py` auto-enforced)

### English Blacklist
Never use in prose, headings, or SVG text:
- `seamless` / `seamlessly` / `effortlessly`
- `publication-grade` / `monograph-grade` / `studio-grade`
- `monumental` / `breathtaking` / `stunning`
- `elevate` / `delve` / `foster` / `empower` / `unleash`
- `game-changer` / `cutting-edge` / `next-gen`
- `synergy` / `pivotal` / `testament to`

### Chinese Blacklist (中文禁用套话)
正文、标题与配图中严禁出现：
- 拔高与公文腔：`赋能`、`打造`、`致力于`、`旨在`、`彰显`、`深耕`、`全方位`、`深度融合`
- 互联网黑话：`闭环`、`抓手`、`沉淀`（指代码/文档时改用“整理 / 收录 / 放在”）、`心智`、`组合拳`
- 宣传册形容词：`出版级`、`杂志级`、`浑然一体`、`生态繁荣`、`未来可期`

## 3. Structural & Punctuation Rules

1. **Kill Binary Clichés**:
   - Ban `"Not just X, it's Y"` / `"More than just X"` / `不仅是……更是……` / `不只是……而是……`. Just state what it does directly.
2. **Drop the Em-Dash Crutch (`—` / `——`)**:
   - LLMs glue slogans onto sentences with em dashes (`Built on X—install in one command` or `功能名 — 排比词一、排比词二与排比词三`).
   - **Hard cap**: at most **1** em dash (`—` or `——`) across an entire README file. Use periods, commas, colons, or split into two short sentences.
3. **Break Forced Triads (事不过三排比癖)**:
   - Avoid mechanical three-part adjective+noun lists (*"clean design, deterministic scripts, and visual QA"*). Vary sentence length and rhythm naturally.
4. **No Self-Congratulatory Poster Copy**:
   - Inside exhibition panels, never write meta-slogans praising the design itself (*"Zero boxy containers"*, *"Edited like a monograph"*). Label actual screens, files, metrics, or stages calmly.
5. **Empirical Honesty for AI & Modeling Papers**:
   - Never write ungrounded claims like `"achieves SOTA"`, `"outperforms all baselines"`, `"revolutionary"`, or `"novel end-to-end framework"` without citing the exact benchmark, split, and numbers from repository logs.
   - Always include metric direction (`↑`/`↓`), units, sample size or seed count (`± std`), and separate locally re-run numbers from historical paper numbers that were not re-executed.
