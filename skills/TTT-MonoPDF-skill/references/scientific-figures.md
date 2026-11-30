# Publication-Grade Scientific Figures (`TTT-MonoPDF-skill`)

When an executive report, benchmark whitepaper, or modeling paper contains **quantitative evidence** (trade-off frontiers, parameter sensitivity surfaces, latency/error distributions, flow conservation, or cost attribution), **never** draw crude hand-coded TikZ bar rectangles or dump default rainbow `matplotlib` PNGs.

Use `scripts/sci_plot.py` to generate **1:1 physical-scale vector `.pdf` figures (`pdf.fonttype = 42`)** with arithmetic conservation checks, and embed them cleanly into XeLaTeX via `\includegraphics[width=\linewidth]{...}`.

---

## 1. Visual Division of Labor Inside One PDF

| Evidence Type | Tool | Examples |
| :--- | :--- | :--- |
| **Qualitative Architecture & State Flow** | **TikZ** (inline `.tex`) | Swimlane responsibility boundaries, layered decoupling stacks, stage pipelines |
| **Quantitative Data, Distributions & Surfaces** | **`scripts/sci_plot.py`** (vector `.pdf`) | `2×2` composite evidence closures: Pareto frontiers (`★`), contour heatmaps, ridgeline KDEs, proportional Sankey ribbons, accounting-closed waterfalls, solid/hollow bubble matrices |
| **Exact Multi-Metric Ledger** | **`booktabs` Three-Line Table** | Exact precision numbers across baselines and ablations |

---

## 2. Five Non-Negotiable Journal Standards

1. **1:1 Physical Width & Vector TrueType (`pdf.fonttype = 42`)**:
   - Design figures at `figsize=(6.693, H)` (`17.0 cm`, exact A4 `\linewidth` with `2 cm` margins in `references/template.tex`).
   - Set `base_size = 8.4–9.0` in `apply_pub_style()` using `Helvetica Neue` + `PingFang SC` so axis labels and callouts match surrounding `9.5–10pt` XeLaTeX prose with zero scaling distortion.
2. **2×2 Composite Evidence Closure Over Sparse Single Charts**:
   - Group related proofs into a tight `2×2` or `1×2` `layout="constrained"` multi-panel figure with left-aligned bold lowercase panel headers (`a  Title`, `b  Title` via `panel_title()`, no parentheses).
3. **Tufte Data-Ink Discipline**:
   - Despine top and right borders (`clean_axis()`), use quiet `0.55pt` structural gridlines, and prefer inline `direct_label()` callouts + `★` optimal markers over boxed corner legends.
4. **Two Validated Color Modes**:
   - `mode="mono"` (**Default for Swiss Monochrome Executive PDFs**): `#14181F` ink + calibrated grays + hollow/solid markers (`○`/`●`) + `////` hatching + `★` knee-point star. Survives black-and-white laser printing with zero loss.
   - `mode="academic"` (**Low-Saturation Journal Mode**): `#252B31` ink + `#2878A5` blue + `#238B85` teal + `#D57C35` ochre accent (reserved for `★` selected optimum, threshold lines, or adverse tails).
5. **Arithmetic Conservation & Anti-Hallucination Audit (`save_verified_figure()`)**:
   - Assert quantitative invariants in Python before saving:
     - Flow / Sankey diagrams: `assert abs(sum_in - sum_out) < 1e-6`
     - Cost / metric waterfalls: `assert abs(baseline + sum(deltas) - final) < 1e-6`
     - Sample counts & table parity: numbers plotted in figures **must** match the numbers cited in `booktabs` tables and prose.
   - Emit `<stem>.evidence.json` alongside `<stem>.pdf` recording the SHA256 digest and verified invariants.

---

## 3. Running & Embedding Into XeLaTeX

```bash
# Run with uv (auto-resolves numpy/matplotlib/scipy) or any scientific Python environment:
uv run "<skill-dir>/scripts/sci_plot.py" --demo /tmp/figs --mode mono
```

In your `.tex` document (`\usepackage{graphicx}`):

```latex
\begin{center}
  \includegraphics[width=\linewidth]{figs/benchmark_quad_mono.pdf}
\end{center}
\vspace{-0.2cm}
\Note{图 1\hspace{0.6em}\textbf{路由门控机制实证闭环（$N=1{,}248$ 条线上回放）}：a 为 48 组候选的成本—漏召非支配前沿（$\star$ 为选定方案 D）；b 为门控阈值 $\tau$ 与摘要窗口响应等高面；c 为四组策略端到端延迟核密度山脊与 2.0\,s SLA 超时尾部；d 为单轮均摊成本增减闭合。}
```
