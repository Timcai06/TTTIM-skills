# Visual, Baseline & Surface Specification (`TTT-Readme-skill`)

## 1. Optical Baseline Grid (`scripts/editorial_panel.py`)

Never place poster typography by guessing top-left `(x, y)` offsets—different fonts have different internal ascender padding. Lock all elements to **typographic baselines (`anchor="ls"` / `"rs"`)** on the `1800px` canvas (`MARGIN = 80`, `INNER_WIDTH = 1640`):

```text
y = 62   ── Top rail baseline: [■ 01 / LABEL] (left, x=80) ........ [CATEGORY] (right, x=1720)
y = 86   ── Top horizontal 2px rule (with 56px 5% accent lead on left)
            (52px breathing air above display cap-height)
y = 210  ── Right pull-quote baseline (`CrimsonPro-Italic`, 56px, 1 short line ≤ 5 words, x=1080)
y = 268  ══ SHARED MASTHEAD BASELINE ═════════════════════════════════════════════════════════
            Left: `BigShoulders-Bold` (168px, x=76, anchor="ls")
            Right: `DMMono-Regular` kicker (22px, ≤ 26 chars, x=1080, anchor="ls")
            (84px vertical breathing gap)
y = 352  ── Top edge of full-width 1640px primary frame
...
y = B    ── Bottom edge of last frame
y = B+42 ── Figure caption baseline (`DMMono-Regular`, 21px, anchor="ls")
y = B+92 ── Clean bottom canvas edge (50px bottom air; NO cramped extra rail by default)
```

### Inside-Frame Composition Rules
- **No Double Mastheads**: The panel already has a display title at `y=268`. Inside the specimen frame, show **actual content** (UI, document layout, diagram, or terminal/code preview)—never a second giant poster headline or self-congratulatory slogan cards.
- **Generous Internal Padding**: Keep at least `7–8%` margin between frame borders and inner text/diagrams, and limit vertical stacking inside any single frame to **3 clear visual groups** so nothing feels squeezed.

---

## 2. Same-Polarity Surface Harmony & 5% Accent

| Role | Dark Asset (`*-dark.svg` / `poster-*.png`) | Light Asset (`*-light.svg` / `poster-*-light.png`) |
| :--- | :--- | :--- |
| Outer canvas | **Transparent (`rgba(0,0,0,0)`)** | **Transparent (`rgba(0,0,0,0)`)** |
| Primary stage fill | `#0f141c` – `#121820` | `#f7f9fc` – `#ffffff` |
| Elevated card fill | `#151c26` | `#ffffff` / `#eef2f7` |
| Hairline / frame (`1px`) | `#303943` / `#3d4652` | `#d0d7de` / `#b7bec6` |
| Primary ink | `#e6edf3` | `#1f2328` |
| Secondary / muted ink | `#8b949e` | `#57606a` |
| **5% Project Accent** | Readable bright hue on dark (e.g. `#e0a96d`, `#5eead4`, `#79c0ff`) | Deeper counterpart on light (e.g. `#9a6700`, `#0f766e`, `#0969da`) |

---

## 3. Approved Panel Layouts

1. **Layout A — Single Full-Width Stage (`height = 1230–1290`)**:
   - Masthead (`baseline_y = 268`) → Single `1640 × 780..840` frame at `(80, 352)` → Caption at `B + 42` → Canvas ends at `B + 92`.
2. **Layout B — Full-Width Hero + Asymmetric Detail Pair (`height = 1480–1520`)**:
   - Masthead (`baseline_y = 268`) → Full-width hero `(80, 352, 1640, 650)` → `34px` gap → Left detail `(80, 1036, 532, 350)` (`cut=20`) + Right detail `(640, 1036, 1080, 350)` (`cut=24`) → Captions at `y = 1428` → Canvas ends at `y = 1480`.
3. **Layout C — Same-Polarity Before / After Comparison (`before_after_split()`)**:
   - Use real browser-rendered HTML/UI captures (`fit="top"` so full page width is preserved without side cropping), never hand-drawn wireframe boxes.
   - Render **both** Before and After in Dark mode (`#0d1117`) for the dark poster and **both** in Light mode (`#ffffff`) for the `-light` poster so surface polarity never clashes; scrub private brand/domain/email strings before capture.
   - Asymmetric `640px` (`Before`, `dim_before=0.86`) + `44px` arrow gutter + `956px` (`After`, `cut=22`, 5% accent square lead) per row (`height = 600–660`), with `84px` vertical breathing gap when stacking two repository comparisons.
4. **Optional Execution Trace Rail**:
   - Only add `timeline_rail()` when illustrating an actual runtime sequence (e.g., `plan → tool_call → reflect → final`), and leave **at least `96px`** between the figure caption baseline and the rail line.

---

## 4. Transparent Hero SVG (`hero-dark.svg` & `hero-light.svg`)

- `viewBox="0 0 840 184" width="840" height="184"`, **transparent root** (soft centered `<ellipse>` glow only).
- Top & bottom calibrated hairlines (`x1="48" x2="792"`), 5% accent diamond markers flanking a short uppercase eyebrow (`≤ 22` chars), `44–46px` italic serif + `/` + bold sans title, and a plain, buzzword-free 1-line subtitle (`14px`).
