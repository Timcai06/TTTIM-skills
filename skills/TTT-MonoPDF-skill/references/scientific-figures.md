# Publication-Grade Scientific Figures & Topographic Surveys (`TTT-MonoPDF-skill`)

When an executive report, benchmark whitepaper, or modeling paper contains **quantitative evidence** (trade-off frontiers, parameter response surfaces, latency/error distributions, flow conservation, or cost attribution), **never** draw crude hand-coded TikZ bar rectangles, rainbow `imshow` heatmaps, or symmetric `(x-x0)^2 + (y-y0)^2` concentric toy circles.

Use `scripts/sci_plot.py` to generate **1:1 natural-size millimeter vector `.pdf` figures (`pdf.fonttype = 42`)** with `pdfinfo`/`pdffonts` preflight checks and SHA-256 `.evidence.json` arithmetic conservation proofs.

---

## 1. Visual Division of Labor Inside One PDF

| Evidence Type | Tool | Examples |
| :--- | :--- | :--- |
| **Qualitative Architecture & State Flow** | **TikZ** (inline `.tex`) | Swimlane responsibility boundaries, layered decoupling stacks, stage pipelines |
| **Quantitative Data, Distributions & Surfaces** | **`scripts/sci_plot.py`** (1:1 mm vector `.pdf`) | `2×2` composite closures: Pareto frontiers, `1:5` scientific topographic contour surveys (`SurveyReticle` + downhill hachures), ridgeline KDEs, accounting-closed waterfalls |
| **Exact Multi-Metric Ledger** | **`booktabs` Three-Line Table** | Exact precision numbers across baselines and ablations (`siunitx` / tabular figures) |

---

## 2. Six Non-Negotiable Paper-Grade Standards

1. **1:1 Natural Millimeter Geometry — Zero `\includegraphics` Scaling**:
   - Size every figure in exact millimeters (`MM = 1 / 25.4`, e.g. `170.0 × 114.0 mm` matching A4 `\linewidth` with `20 mm` margins) using explicit `GridSpec` or `make_mm_figure(width_mm, height_mm, margins_mm)` rather than `tight_layout` or `bbox_inches="tight"`.
   - Embed in XeLaTeX at **100% natural scale** (`\includegraphics{figs/benchmark_quad_mono.pdf}` with **no `width=` scaling**), so `7.7pt` axis labels, `8.7pt` panel titles, `0.5pt` spines, and `0.42pt` grid hairlines never distort, and stacked panels align vertically to `< 0.1 mm`.
2. **Cartographic Topographic Contours (`topographic_contour_survey()`) — Ban Toy Bullseyes**:
   - Real loss/cost/parameter landscapes exhibit **asymmetric penalty ridges, domain-warped gullies, saddle cols (`◇`), and a quiet convergence basin**—never concentric ellipses from a textbook quadratic.
   - Render **20+ elevation levels in a Swisstopo `1:5` cadence**: 4 fine intermediate contours (`0.33pt` muted stroke, progressive opacity) per **1 bold index contour (`0.76pt` primary ink / deep pine `#1D6A4F`)**, paired with **perpendicular downhill hachure ticks (`-∇Z`)** and a **`SurveyReticle`** (dashed feasible envelope + 4-corner L-bracket target sector + center datum dot) instead of a cartoon 5-point star.
3. **Honest State Encoding & Grayscale Separability (`chart-ref` Rules)**:
   - Never conflate zero, missing, and incomplete buckets: encode **real `0`** as a `1.5pt` baseline ink cap, **missing data** as a baseline hollow circle `○` + note (excluded from denominators, never bridged across days), and **partial/open windows** as stroked hollow bars/markers.
   - Insert a `0.4pt` white hairline gap between stacked segments of similar luminance so charts remain legible in monochrome print.
4. **Two Validated Palettes**:
   - `mode="mono"` (**Default for Monochrome Executive PDFs**): `#14181F` ink + multi-stop survey grays + `////` hatching + precision reticle/markers.
   - `mode="academic"` (**Restrained Scientific Survey Mode**): `#1B1D1C` ink + `#1D6A4F` pine index contours + `#2878A5` steel blue + `#C26D27` ochre threshold/knee accent.
5. **Preflight & Arithmetic Conservation Audit (`save_verified_figure()`)**:
   - `verify_pdf_figure()` runs `pdfinfo` + `pdffonts` to assert physical size within `±0.25 mm` and **zero Type 3 bitmap fonts**.
   - Assert exact conservation (`abs(baseline + sum(deltas) - final) < 1e-9`, integer half-up share rounding noted in captions when `≠ 100.0%`) and write `<stem>.evidence.json`.

---

## 3. Running & Embedding Into XeLaTeX

```bash
# Run with uv or scientific Python (numpy, matplotlib, scipy):
uv run "<skill-dir>/scripts/sci_plot.py" --demo /tmp/figs --mode academic
```

In `.tex` (`\usepackage{graphicx}`, natural 1:1 inclusion at `170 mm` `\linewidth`):

```latex
\begin{center}
  \includegraphics{figs/benchmark_quad_academic.pdf}
\end{center}
\vspace{-0.2cm}
\Note{图 1\hspace{0.6em}\textbf{路由门控机制实证与参数势能面测绘（$N=1{,}248$）}：a 为 53 组候选的成本—漏召非支配前沿；b 为门控阈值 $\tau$ 与摘要窗口 $W$ 的 21 层 1:5 计曲线测绘等高图（含示坡线、鞍部 $\diamond$ 与可行包络准星）；c 为四组策略延迟核密度山脊；d 为单轮均摊成本增减闭合。}
```
