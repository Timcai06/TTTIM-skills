---
name: TTT-MonoPDF-skill
description: Generate minimalist Swiss-editorial Chinese/English executive briefs, benchmark whitepapers, and modeling reports as PDFs via XeLaTeX (ctexart + PingFang SC / Helvetica Neue + TikZ) paired with 1:1 mm paper-grade Python vector scientific figures (2x2 Pareto frontiers, 1:5 topographic contour surveys with downhill hachures & SurveyReticle, ridgeline KDEs, and accounting-closed waterfalls). Use when the user asks for a polished executive brief, technical architecture report, benchmark/ablation report, mathematical modeling paper, reimbursement summary, or design-grade PDF. Do NOT use for plain Markdown notes, slides/PPTX, or HTML web pages.
---

# Swiss Editorial PDF & Topographic Scientific Figures (`TTT-MonoPDF-skill`)

Produce calm, authoritative Chinese/English PDFs via XeLaTeX (`ctexart`) combining **Swiss typographic hierarchy**, **flat TikZ architecture diagrams**, **1:1 millimeter Python vector scientific figures (`scripts/sci_plot.py`)**, and **three-line `booktabs` tables**.

## Visual Evidence Division of Labor ("The Iron Triangle")

Never force one tool to do everything:
1. **Qualitative Architecture & Workflows → Inline `TikZ`**:
   - Swimlane responsibility matrices, layered decoupling stacks, dual-temporal timelines, state routing topologies.
2. **Quantitative Data, Distributions & Surfaces → 1:1 mm Python Vector PDF (`scripts/sci_plot.py`)**:
   - Read `references/scientific-figures.md` whenever the document involves benchmarks, ablations, simulations, usage telemetry, cost attribution, or parameter sweeps.
   - Build figures at **exact physical millimeters** (`170.0 mm` A4 `\linewidth`, `pdf.fonttype = 42`, zero `tight_layout` drift) and include them at **100% natural scale (`\includegraphics{...}` with no `width=` scaling)** so typography, `0.5pt` spines, and `0.42pt` grid hairlines match the surrounding page 1:1.
   - For 2D parameter/loss surfaces, use **`topographic_contour_survey()`** (Swisstopo `1:5` index/minor contour cadence across 21 levels + perpendicular downhill hachures + `SurveyReticle` feasible envelope & corner-bracket convergence sector)—never plot concentric `(x-x0)^2 + (y-y0)^2` toy bullseyes or blurred rainbow `imshow` maps.
   - Default to `mode="mono"` (Swiss black/white/gray + hatches) for monochrome executive briefs; use `mode="academic"` (`#1B1D1C` ink + `#1D6A4F` pine index contours + `#2878A5` steel blue + `#C26D27` ochre accent) for scientific or modeling papers.
3. **Exact Multi-Metric Ledger → `booktabs` Three-Line Table**:
   - `\TopRule 0.7pt Ink`, `\HeadRule 0.5pt Hair`, `\RowRule 0.3pt Hair`, `\BotRule 0.7pt Ink`, `8pt` gray `\ColHead`. Every number in prose, figures, and tables must satisfy exact arithmetic parity (explicitly separating real `0`, `missing`, and `partial` states).

## Core Typographic & Page System

1. **Palette**:
   - `Ink` (`#111111`), `Sub` (`#5C5C5C`), `Mute` (`#8C8C8C`), `Hair` (`#D6D6D6`), `Fill` (`#F2F2F2`), `Fill2` (`#E4E4E4`).
   - Cover page only: `DarkBg` (`#000000`), `DarkSub` (`#A6A6A6`), `DarkLine` (`#3A3A3A`).
2. **Typography (macOS sans-serif)**:
   - Latin: `Helvetica Neue` (Regular / Bold / Medium / UltraLight).
   - CJK: `PingFang SC` (Regular / Semibold / Medium / Thin), with `\xeCJKDeclareCharClass{CJK}{"2192, "2190}` for clean arrows.
   - Use **UltraLight / Thin** selectively on 1 secondary cover KPI for editorial contrast.
3. **Cover Page (Pure Black `#000000`, strictly 1 page)**:
   - Top brand/date rule → concise subtitle + `32pt` bold title → oversized hero motif (`100–124pt`) → 3-column `minipage[t]{0.3\linewidth}` KPI summary → numbered TOC (`\pageref`) → bottom page count (`共 \pageref{LastPage} 页`).
4. **Interior Pages (Pure White, airy pacing)**:
   - Running header/footer (`fancyhdr`), `\Section{num}{short}{title}{lead}` opener (`1.3pt` black rule + `28pt` bold title), crisp `\KeyBox` callouts (`0.9pt` black border), TikZ topologies, 1:1 `\includegraphics{...}` vector scientific figures, and three-line tables.

## Mandatory Workflow & Verification

1. **Generate & Preflight Quantitative Figures First** (when data/benchmarks exist):
   - Follow `references/scientific-figures.md` and `scripts/sci_plot.py` (`uv run "<skill-dir>/scripts/sci_plot.py" ...`).
   - Verify `pdfinfo`/`pdffonts` preflight (`±0.25 mm` physical size, zero Type 3 fonts), conservation invariants (`baseline + sum(deltas) == final`), and PNG preview legibility before compiling LaTeX.
2. **Author `.tex` from `references/template.tex`**:
   - Embed 1:1 natural-size vector figures via `\includegraphics{...}`.
3. **Compile Twice with XeLaTeX**:
   ```bash
   /Library/TeX/texbin/xelatex -interaction=nonstopmode "<file>.tex"
   /Library/TeX/texbin/xelatex -interaction=nonstopmode "<file>.tex"
   ```
   Confirm **zero errors, zero undefined references, zero missing glyphs, and zero `Overfull \hbox` / `Overfull \vbox`**.
4. **Page-by-Page Visual QA (Mandatory)**:
   ```bash
   pdftoppm -png -r 150 "<file>.pdf" /tmp/pdf_qa/page
   ```
   Inspect **every** rendered page image: verify cover fits strictly on page 1, figure fonts match body typography at 1:1 scale, zero text overlaps, and comfortable whitespace. Fix and recompile until spotless, then clean `.aux`, `.log`, `.out` artifacts.
