#!/usr/bin/env python3
"""Render @2x Three-Persona Triptych spread for TTT-Readme-skill (public desensitized specimens)."""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "skills" / "TTT-Readme-skill" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import browser_stage  # noqa: E402
import provenance  # noqa: E402
import qa_geometry  # noqa: E402


def build_triptych_html(light: bool) -> str:
    ink = "#181c20" if light else "#edf2f7"
    muted = "#57606a" if light else "#8b949e"
    rule = "rgba(24,28,32,0.14)" if light else "rgba(230,237,243,0.14)"

    card_bg = "#ffffff" if light else "#0e1319"
    card_bg_alt = "#f7f9fb" if light else "#111820"
    border = "rgba(24,28,32,0.14)" if light else "rgba(255,255,255,0.12)"
    shadow = (
        "0 20px 44px -16px rgba(15,23,42,0.16), 0 3px 10px rgba(15,23,42,0.06)"
        if light
        else "0 26px 54px -16px rgba(0,0,0,0.72), 0 0 0 1px rgba(255,255,255,0.06)"
    )

    pine = "#1d6a4f" if light else "#8fe3c0"
    amber = "#c26d27" if light else "#e8a25c"
    cyan = "#0b6e75" if light else "#63e6be"
    orange = "#d9480f" if light else "#ff6b2b"
    bar_track = "#e6ebf0" if light else "#1d2632"
    code_bg = "#f1f5f9" if light else "#090d12"

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
{browser_stage.font_face_css()}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1140px; height: 452px; background: transparent; overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', 'PingFang SC', sans-serif;
  color: {ink}; -webkit-font-smoothing: antialiased;
}}
.stage {{ width: 1140px; height: 452px; padding: 14px 22px 22px; }}
.topbar {{
  display: flex; align-items: baseline; justify-content: space-between;
  padding-bottom: 10px; border-bottom: 1px solid {rule}; margin-bottom: 16px;
}}
.kicker {{
  font-family: 'DMMono', monospace; font-size: 11px; letter-spacing: 0.12em;
  color: {muted}; text-transform: uppercase;
}}
.kicker em {{
  font-family: 'Newsreader', Georgia, serif; font-style: italic; font-size: 16.5px;
  letter-spacing: 0; color: {ink}; text-transform: none; margin-left: 8px;
}}
.grid {{
  display: grid; grid-template-columns: 1fr 1.08fr 0.95fr; gap: 18px; height: 372px; align-items: stretch;
}}
.card {{
  background: {card_bg}; border: 1px solid {border}; border-radius: 10px;
  box-shadow: {shadow}; padding: 18px 18px 16px; display: flex; flex-direction: column;
  position: relative; overflow: hidden;
}}
.card.mid {{
  background: {card_bg_alt}; transform: translateY(-4px);
  border-color: {'rgba(29,106,79,0.32)' if light else 'rgba(143,227,192,0.28)'};
}}
.persona-tag {{
  font-family: 'DMMono', monospace; font-size: 10px; letter-spacing: 0.1em;
  text-transform: uppercase; display: flex; justify-content: space-between; margin-bottom: 10px;
}}
.double-rule {{
  border-top: 2px solid {ink}; border-bottom: 1px solid {rule}; height: 5px; margin-bottom: 10px; position: relative;
}}
.double-rule::before {{
  content: ''; position: absolute; left: 0; top: -2px; width: 48px; height: 2px; background: {pine};
}}
.p-title {{ font-size: 22px; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 4px; }}
.p-title i {{ font-family: 'Newsreader', Georgia, serif; font-weight: 400; font-style: italic; }}
.p-sub {{ font-size: 11.5px; color: {muted}; line-height: 1.45; margin-bottom: 12px; }}
.kpi-row {{
  display: grid; grid-template-columns: repeat(3, 1fr); border-top: 1px solid {rule}; border-bottom: 1px solid {rule};
  padding: 7px 0; margin-bottom: 12px; font-family: 'DMMono', monospace;
}}
.kpi-v {{ font-family: 'BigShoulders', sans-serif; font-size: 18px; font-weight: 700; color: {ink}; }}
.kpi-l {{ font-size: 9px; color: {muted}; }}
.sec-line {{
  font-family: 'Newsreader', Georgia, serif; font-style: italic; font-size: 13px; color: {pine};
  border-top: 1px solid {rule}; padding-top: 8px; margin-bottom: 8px;
}}
.sec-line b {{ font-family: -apple-system, sans-serif; font-style: normal; color: {ink}; font-size: 12px; margin-left: 6px; }}
.lollipop {{ display: flex; flex-direction: column; gap: 7px; font-family: 'DMMono', monospace; font-size: 10px; margin-top: auto; }}
.l-row {{ display: grid; grid-template-columns: 84px 1fr 38px; align-items: center; gap: 8px; }}
.l-track {{ height: 6px; background: {bar_track}; border-radius: 3px; position: relative; }}
.l-fill {{ height: 2px; top: 2px; position: absolute; left: 0; background: {pine}; }}
.l-dot {{ width: 7px; height: 7px; border-radius: 50%; border: 2px solid {pine}; background: {card_bg}; position: absolute; top: -0.5px; }}
.l-row.ours .l-fill {{ background: {amber}; }}
.l-row.ours .l-dot {{ background: {amber}; border-color: {amber}; }}

/* Card 2: Product Stage */
.stage-frame {{
  background: {code_bg}; border: 1px solid {border}; border-radius: 8px; padding: 12px; flex: 1;
  display: flex; flex-direction: column; gap: 8px; position: relative;
}}
.tl-head {{ display: flex; justify-content: space-between; font-family: 'DMMono', monospace; font-size: 10px; color: {muted}; }}
.tl-axis {{
  height: 16px; border-bottom: 1px solid {rule}; display: flex; justify-content: space-between;
  font-family: 'DMMono', monospace; font-size: 9px; color: {muted}; align-items: center;
}}
.tl-item {{ display: grid; grid-template-columns: 118px 1fr; align-items: center; gap: 8px; font-size: 10.5px; }}
.tl-old {{ color: {muted}; text-decoration: line-through; font-size: 10px; }}
.tl-bar-old {{ height: 3px; width: 52%; background: {muted}; opacity: 0.35; border-radius: 2px; position: relative; }}
.tl-bar-act {{ height: 4px; margin-left: 48%; width: 52%; background: {cyan}; border-radius: 2px; box-shadow: 0 0 10px rgba(99,230,190,0.35); }}
.tl-bar-full {{ height: 4px; width: 92%; background: {cyan}; border-radius: 2px; }}
.arch-mini {{
  display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; font-family: 'DMMono', monospace; font-size: 9.5px;
}}
.arch-node {{ border: 1px solid {border}; padding: 6px 8px; }}
.arch-node.acc {{ border-color: {cyan}; color: {ink}; }}

/* Card 3: CLI Instrument */
.cli-term {{
  background: {code_bg}; border: 1px solid {border}; border-radius: 7px; padding: 11px 12px;
  font-family: 'DMMono', monospace; font-size: 10px; line-height: 1.55; flex: 1;
}}
.prompt {{ color: {orange}; font-weight: 700; }}
.ok {{ color: {pine}; }}
.dim {{ color: {muted}; }}
.route-tbl {{
  margin-top: 10px; border-top: 1px solid {rule}; padding-top: 8px;
  font-family: 'DMMono', monospace; font-size: 10px; display: grid; gap: 5px;
}}
.r-line {{ display: flex; justify-content: space-between; }}
</style></head>
<body>
  <div class="stage">
    <div class="topbar">
      <div class="kicker">02 / BESPOKE PERSONAS <em>TTT-Readme-skill</em></div>
      <div class="kicker">ONE SKILL · THREE DISTINCT EDITORIAL FACES · ZERO COOKIE-CUTTER TEMPLATES</div>
    </div>
    <div class="grid">
      <!-- Persona I: AI Research Paper -->
      <div class="card">
        <div class="persona-tag"><span style="color:{pine}">PERSONA I · AI PAPER</span><span class="dim">NATURE / NEURIPS</span></div>
        <div class="double-rule"></div>
        <div class="p-title"><i>Chrono</i> : SSM-v2</div>
        <div class="p-sub"><b>Abstract.</b> Dual-store state space memory with deterministic G0 read gating and bounded carry.</div>
        <div class="kpi-row">
          <div><div class="kpi-v">95.8%</div><div class="kpi-l">RECALL@1</div></div>
          <div><div class="kpi-v">0.80</div><div class="kpi-l">G0 GATE</div></div>
          <div><div class="kpi-v">0 DEPS</div><div class="kpi-l">STDLIB</div></div>
        </div>
        <div class="sec-line">§ 01 <b>Empirical Ablation (N=24)</b></div>
        <div class="lollipop">
          <div class="l-row"><span>BoW base</span><div class="l-track"><div class="l-fill" style="width:68%"></div><div class="l-dot" style="left:68%"></div></div><span>75.0%</span></div>
          <div class="l-row"><span>+ Dense E5</span><div class="l-track"><div class="l-fill" style="width:84%"></div><div class="l-dot" style="left:84%"></div></div><span>84.7%</span></div>
          <div class="l-row ours"><span style="color:{amber};font-weight:700">+ G0 + BGE</span><div class="l-track"><div class="l-fill" style="width:95%"></div><div class="l-dot" style="left:95%"></div></div><span style="color:{amber};font-weight:700">95.8%</span></div>
        </div>
      </div>

      <!-- Persona II: Interactive Product Exhibition -->
      <div class="card mid">
        <div class="persona-tag"><span style="color:{cyan}">PERSONA II · LIVE PRODUCT</span><span class="dim">NATIVE PALETTE</span></div>
        <div class="p-title">Strata <span style="font-weight:300;color:{muted}">/</span> Console</div>
        <div class="p-sub">Drives live UI into signature states (bitemporal timelines &amp; graphs) instead of dull CRUD screenshots.</div>
        <div class="stage-frame">
          <div class="tl-head"><span>BITEMPORAL MEMORY TIMELINE</span><span style="color:{cyan}">● 4 ACTIVE · 2 SUPERSEDED</span></div>
          <div class="tl-axis"><span>09-26</span><span>10-08</span><span>10-19</span><span style="color:{cyan}">NOW ●</span></div>
          <div class="tl-item"><span class="tl-old">○ HQ: Shanghai</span><div class="tl-bar-old"></div></div>
          <div class="tl-item"><span>● HQ: Singapore</span><div class="tl-bar-act"></div></div>
          <div class="tl-item"><span class="tl-old">○ Plan: Free tier</span><div class="tl-bar-old"></div></div>
          <div class="tl-item"><span>● Plan: Team (12)</span><div class="tl-bar-act"></div></div>
          <div class="tl-item"><span>● Digest: Slack</span><div class="tl-bar-full"></div></div>
        </div>
        <div class="arch-mini">
          <div class="arch-node acc">01 Go API · OpenAPI</div>
          <div class="arch-node">02 pgvector · Ledger</div>
        </div>
      </div>

      <!-- Persona III: Precision CLI Instrument -->
      <div class="card">
        <div class="persona-tag"><span style="color:{orange}">PERSONA III · UNIX CLI</span><span class="dim">45-LINE MANUAL</span></div>
        <div class="p-title" style="font-family:'BigShoulders',sans-serif;letter-spacing:0.03em;font-size:24px">TRACE <span style="color:{orange}">//</span> PROBE</div>
        <div class="p-sub">Compact manpage rhythm: 1-line install + real PTY capture + flag routing. Zero filler plates.</div>
        <div class="cli-term">
          <div><span class="prompt">$</span> uvx trace-probe ./src --depth 2</div>
          <div class="dim">scanning 42 modules (AST)...</div>
          <div><span class="ok">✓</span> graph   19 nodes · 0 cycles</div>
          <div><span class="ok">✓</span> apca    min |Lc| = 64.2 (PASS)</div>
          <div><span class="ok">✓</span> mobile  390px reflow clean</div>
          <div class="dim" style="margin-top:6px">exit 0 · 0.14 s</div>
        </div>
        <div class="route-tbl">
          <div class="r-line"><span>--spec out.toml</span><span class="dim">emit topology</span></div>
          <div class="r-line"><span>--render-qa dir</span><span class="dim">880 / 390px gate</span></div>
        </div>
      </div>
    </div>
  </div>
</body></html>"""


def main() -> int:
    out_dir = REPO / "assets" / "readme"
    dark_p = out_dir / "poster-readme-personas.png"
    light_p = out_dir / "poster-readme-personas-light.png"

    browser_stage.capture_transparent_html(build_triptych_html(False), dark_p, css_width=1140, css_height=452, scale=2)
    browser_stage.capture_transparent_html(build_triptych_html(True), light_p, css_width=1140, css_height=452, scale=2)

    for is_l, p in [(False, dark_p), (True, light_p)]:
        issue = qa_geometry.polarity_issue(Image.open(p), is_l, p.name)
        print(f"Wrote {p} | polarity_issue={issue}")

    provenance.record(
        REPO,
        [dark_p, light_p],
        cmd="python3 assets/readme/build_personas_spread.py",
        inputs=[Path(__file__)],
        note="@2x transparent 3-persona adaptation triptych for TTT-Readme-skill",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
