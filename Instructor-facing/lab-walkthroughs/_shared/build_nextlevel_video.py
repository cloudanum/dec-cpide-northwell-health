#!/usr/bin/env python3
"""Next-Level 1920x980 @ 30fps Demo Walkthrough Video Builder for GCP Trainer Labs.

Produces broadcast-grade, instructor-demoable MP4 walkthroughs featuring:
1. Headless-Chrome rendered 2x Retina Executive HTML/CSS/SVG Cards:
   - Opening Architecture Hero with inline SVG pipeline diagram
   - Task Engineering Briefs with syntax-highlighted SQL/CLI code blocks
   - Dedicated ⚠️ PITFALLS TO AVOID visual warning matrices
   - Production Design Patterns vs. Anti-Patterns comparison cards
   - Verified Telemetry & Scorecard summaries
2. Edge-to-edge Widescreen 2x Retina Console Stage (1864x844 inside 1920x980):
   - Glowing color-coded callout highlight boxes & numbered step labels
   - Prominent ⚠️ PITFALL TO AVOID live console alert banners
   - Smooth 30fps cubic-eased focal camera zoom-ins onto SQL, DAGs, metrics & logs
   - Persistent Google 4-color header HUD, live Score counter & timeline progress bar

100% compatible with create-lab-walkthrough-gcptrainer/scripts/validate_walkthrough.py
(1920x980 H.264 yuv420p + 48kHz stereo AAC, navy #0d1629 transitions).
"""
from __future__ import annotations

import html
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 980
FPS = 30
STAGE_X, STAGE_Y = 28, 58
STAGE_W, STAGE_H = 1864, 844  # y: 58..902

BG_DARK = (13, 22, 41)        # #0d1629
HUD_BG = (10, 17, 32)         # #0a1120
STAGE_BORDER = (45, 64, 99)
WHITE = (248, 250, 252)
MUTED = (180, 194, 216)

COLORS = {
    "blue": ((59, 130, 246), (29, 78, 216), (239, 246, 255)),
    "green": ((34, 197, 94), (21, 128, 61), (240, 253, 244)),
    "amber": ((245, 158, 11), (180, 83, 9), (255, 251, 235)),
    "red": ((239, 68, 68), (185, 28, 28), (254, 242, 242)),
    "purple": ((168, 85, 247), (107, 33, 168), (250, 245, 255)),
}

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/System/Library/Fonts/SFNS.ttf", FONT_BOLD, FONT_REG]
        if not bold
        else [FONT_BOLD, "/System/Library/Fonts/SFNS.ttf", FONT_REG]
    )
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default(size=size)


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_sz: int, min_sz: int = 18, bold: bool = False):
    sz = start_sz
    while sz > min_sz:
        f = get_font(sz, bold=bold)
        if draw.textbbox((0, 0), text, font=f)[2] <= max_w:
            return f
        sz -= 1
    return get_font(min_sz, bold=bold)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


def esc(s: object) -> str:
    return html.escape(str(s or ""))


def format_inline_code(text: str) -> str:
    """Turn `code` spans in bullets into styled badges."""
    parts = str(text).split("`")
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(f'<code class="inline">{esc(part)}</code>')
        else:
            out.append(esc(part))
    return "".join(out)


def build_card_html(segment: dict, manifest: dict, progress_pct: float) -> str:
    card_type = segment.get("card_type", "standard")
    lab_badge = segment.get("lab_badge") or manifest.get("lab_badge", "CPIDE · NORTHWELL HEALTH")
    score_badge = segment.get("score_badge") or manifest.get("score_badge", "")
    kicker = segment.get("kicker", "")
    title = segment.get("title", "")
    subtitle = segment.get("subtitle", "")
    bullets = segment.get("bullets", [])
    footer = segment.get("footer", "")

    is_pitfall_card = card_type == "pitfalls" or "pitfall" in kicker.lower() or "pitfall" in title.lower()
    accent = "#f59e0b" if is_pitfall_card else "#38bdf8"
    pill_bg = "rgba(245,158,11,0.16)" if is_pitfall_card else "rgba(56,189,248,0.14)"
    pill_border = "rgba(245,158,11,0.55)" if is_pitfall_card else "rgba(56,189,248,0.45)"

    score_html = ""
    if score_badge:
        is_warn = "warn" in score_badge.lower() or "pitfall" in score_badge.lower()
        sc_col = "#fbbf24" if is_warn else "#4ade80"
        sc_bg = "rgba(245,158,11,0.16)" if is_warn else "rgba(34,197,94,0.16)"
        score_html = f'<div class="score-pill" style="color:{sc_col};background:{sc_bg};border-color:{sc_col}66">{esc(score_badge)}</div>'

    # Build main body depending on card_type
    if card_type == "pitfalls" and segment.get("pitfalls"):
        cards_html = []
        for idx, p in enumerate(segment["pitfalls"][:6], 1):
            cards_html.append(f"""
            <div class="pitfall-item">
              <div class="pf-head">
                <span class="pf-num">PITFALL #{idx}</span>
                <span class="pf-trap">{format_inline_code(p.get("trap", ""))}</span>
              </div>
              <div class="pf-row"><span class="tag-bad">WHAT GOES WRONG</span> <span>{format_inline_code(p.get("impact", ""))}</span></div>
              <div class="pf-row"><span class="tag-good">HOW TO AVOID</span> <span>{format_inline_code(p.get("avoid", ""))}</span></div>
            </div>
            """)
        body_html = f'<div class="pitfall-grid">{"".join(cards_html)}</div>'
    elif card_type == "patterns" and segment.get("patterns"):
        rows_html = []
        for p in segment["patterns"][:3]:
            rows_html.append(f"""
            <div class="pat-pair">
              <div class="pat-box pat-good">
                <div class="pat-kicker">✓ PRODUCTION DESIGN PATTERN</div>
                <div class="pat-title">{format_inline_code(p.get("good_title", ""))}</div>
                <div class="pat-desc">{format_inline_code(p.get("good_body", ""))}</div>
              </div>
              <div class="pat-box pat-bad">
                <div class="pat-kicker">✕ ANTI-PATTERN TO AVOID</div>
                <div class="pat-title">{format_inline_code(p.get("bad_title", ""))}</div>
                <div class="pat-desc">{format_inline_code(p.get("bad_body", ""))}</div>
              </div>
            </div>
            """)
        body_html = f'<div class="pat-stack">{"".join(rows_html)}</div>'
    elif card_type == "summary" and segment.get("kpis"):
        kpi_html = "".join(
            f'<div class="kpi-card"><div class="kpi-val">{esc(k.get("value",""))}</div>'
            f'<div class="kpi-lbl">{esc(k.get("label",""))}</div>'
            f'<div class="kpi-sub">{esc(k.get("sub",""))}</div></div>'
            for k in segment["kpis"][:5]
        )
        b_html = "".join(f'<li>{format_inline_code(b)}</li>' for b in bullets[:5])
        body_html = f"""
        <div class="kpi-row">{kpi_html}</div>
        <div class="glass-panel" style="margin-top:22px">
          <div class="panel-kicker">VERIFIED ENGINEERING TAKEAWAYS</div>
          <ul class="bullet-list compact">{b_html}</ul>
        </div>
        """
    elif segment.get("svg") or segment.get("code"):
        b_html = "".join(f'<li>{format_inline_code(b)}</li>' for b in bullets)
        warn_box = ""
        if segment.get("pitfall_callout"):
            warn_box = f"""
            <div class="inline-pitfall">
              <div class="ip-kicker">⚠️ WATCH OUT FOR THIS PITFALL</div>
              <div class="ip-body">{format_inline_code(segment["pitfall_callout"])}</div>
            </div>
            """
        left_col = f"""
        <div class="col-left">
          <div class="glass-panel">
            <div class="panel-kicker">{esc(segment.get("left_kicker", "KEY STEPS & VERIFIED RESULTS"))}</div>
            <ul class="bullet-list">{b_html}</ul>
          </div>
          {warn_box}
        </div>
        """
        if segment.get("svg"):
            right_inner = f"""
            <div class="svg-card">
              <div class="svg-header">{esc(segment.get("diagram_title", "END-TO-END PIPELINE ARCHITECTURE"))}</div>
              <div class="svg-wrap">{segment["svg"]}</div>
            </div>
            """
        else:
            code_title = segment.get("code_title", "VERIFIED SQL / CLI")
            right_inner = f"""
            <div class="code-card">
              <div class="code-topbar">
                <div class="dots"><span></span><span></span><span></span></div>
                <div class="code-title">{esc(code_title)}</div>
              </div>
              <pre class="code-pre">{esc(segment["code"])}</pre>
            </div>
            """
        body_html = f'<div class="two-col">{left_col}<div class="col-right">{right_inner}</div></div>'
    else:
        b_html = "".join(
            f'<li><span class="b-idx">{i}</span><div>{format_inline_code(b)}</div></li>'
            for i, b in enumerate(bullets, 1)
        )
        warn_box = ""
        if segment.get("pitfall_callout"):
            warn_box = f"""
            <div class="inline-pitfall" style="margin-top:20px">
              <div class="ip-kicker">⚠️ CRITICAL PITFALL TO AVOID</div>
              <div class="ip-body">{format_inline_code(segment["pitfall_callout"])}</div>
            </div>
            """
        body_html = f"""
        <div class="glass-panel wide">
          <ul class="numbered-list {'pitfall-accent' if is_pitfall_card else ''}">{b_html}</ul>
        </div>
        {warn_box}
        """

    sub_html = f'<div class="subtitle">{format_inline_code(subtitle)}</div>' if subtitle else ""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {W}px; height: {H}px; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    background: radial-gradient(circle at 82% 16%, #1a2c4e 0%, #0d1629 58%, #09101f 100%);
    color: #f8fafc;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .gbar {{
    height: 6px; width: 100%; display: flex; flex-shrink: 0;
  }}
  .gbar div {{ flex: 1; }}
  .top-hud {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 20px 64px 0 64px; flex-shrink: 0;
  }}
  .badge-row {{ display: flex; align-items: center; gap: 14px; }}
  .lab-pill {{
    font-size: 16px; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase;
    padding: 6px 14px; border-radius: 999px;
    background: {pill_bg}; border: 1px solid {pill_border}; color: {accent};
  }}
  .kicker {{
    font-size: 18px; font-weight: 700; letter-spacing: 1.4px; text-transform: uppercase;
    color: {accent};
  }}
  .score-pill {{
    font-size: 17px; font-weight: 800; letter-spacing: 0.8px;
    padding: 8px 20px; border-radius: 999px; border: 1.5px solid;
  }}
  .main {{
    flex: 1; padding: 18px 64px 14px 64px;
    display: flex; flex-direction: column; justify-content: center; min-height: 0;
  }}
  h1 {{
    font-size: 48px; font-weight: 800; line-height: 1.12; letter-spacing: -0.6px;
    color: #ffffff; margin-bottom: 10px;
  }}
  .subtitle {{
    font-size: 22px; color: #cbd5e1; margin-bottom: 20px; line-height: 1.35;
  }}
  code.inline {{
    font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.88em;
    background: rgba(56, 189, 248, 0.16); color: #7dd3fc;
    padding: 2px 8px; border-radius: 6px; border: 1px solid rgba(56,189,248,0.28);
  }}
  .two-col {{
    display: grid; grid-template-columns: 1.02fr 1.08fr; gap: 28px; align-items: stretch; margin-top: 10px;
  }}
  .col-left {{ display: flex; flex-direction: column; gap: 16px; justify-content: center; }}
  .col-right {{ display: flex; flex-direction: column; justify-content: center; }}
  .glass-panel {{
    background: rgba(19, 32, 58, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-left: 5px solid {accent};
    border-radius: 16px; padding: 24px 28px;
    box-shadow: 0 18px 40px rgba(0,0,0,0.32);
  }}
  .glass-panel.wide {{ padding: 28px 36px; margin-top: 8px; }}
  .panel-kicker {{
    font-size: 14px; font-weight: 800; letter-spacing: 1.5px; color: {accent};
    text-transform: uppercase; margin-bottom: 14px;
  }}
  .bullet-list {{ list-style: none; display: flex; flex-direction: column; gap: 14px; }}
  .bullet-list.compact {{ gap: 10px; }}
  .bullet-list li {{
    font-size: 22px; line-height: 1.38; color: #e2e8f0;
    padding-left: 24px; position: relative;
  }}
  .bullet-list li::before {{
    content: "▸"; position: absolute; left: 0; color: {accent}; font-weight: 900;
  }}
  .numbered-list {{ list-style: none; display: flex; flex-direction: column; gap: 18px; }}
  .numbered-list li {{
    display: flex; align-items: flex-start; gap: 18px;
    font-size: 25px; line-height: 1.36; color: #f1f5f9;
  }}
  .b-idx {{
    width: 36px; height: 36px; border-radius: 50%; flex-shrink: 0;
    background: rgba(56,189,248,0.2); border: 1.5px solid #38bdf8;
    color: #7dd3fc; font-weight: 800; font-size: 18px;
    display: flex; align-items: center; justify-content: center; margin-top: 2px;
  }}
  .numbered-list.pitfall-accent .b-idx {{
    background: rgba(245,158,11,0.22); border-color: #f59e0b; color: #fde68a;
  }}
  .inline-pitfall {{
    background: linear-gradient(90deg, rgba(180,83,9,0.34), rgba(127,29,29,0.28));
    border: 1.5px solid rgba(245, 158, 11, 0.68); border-left: 6px solid #f59e0b;
    border-radius: 14px; padding: 16px 22px;
  }}
  .ip-kicker {{ font-size: 14px; font-weight: 800; color: #fbbf24; letter-spacing: 1.3px; margin-bottom: 6px; }}
  .ip-body {{ font-size: 20px; line-height: 1.35; color: #fef3c7; }}
  .svg-card {{
    background: #ffffff; color: #0f172a; border-radius: 18px; padding: 18px 22px;
    border: 2px solid rgba(56,189,248,0.45);
    box-shadow: 0 20px 44px rgba(0,0,0,0.4);
  }}
  .svg-header {{
    font-size: 13px; font-weight: 800; letter-spacing: 1.4px; color: #1d4ed8;
    text-transform: uppercase; margin-bottom: 8px;
  }}
  .svg-wrap svg {{ width: 100%; height: auto; max-height: 520px; display: block; }}
  .code-card {{
    background: #090f1d; border: 1.5px solid rgba(96, 165, 250, 0.38);
    border-radius: 16px; overflow: hidden; box-shadow: 0 20px 44px rgba(0,0,0,0.45);
  }}
  .code-topbar {{
    background: #111c33; padding: 11px 18px; display: flex; align-items: center; gap: 14px;
    border-bottom: 1px solid rgba(148,163,184,0.2);
  }}
  .dots {{ display: flex; gap: 7px; }}
  .dots span {{ width: 12px; height: 12px; border-radius: 50%; display: inline-block; }}
  .dots span:nth-child(1) {{ background: #ef4444; }}
  .dots span:nth-child(2) {{ background: #f59e0b; }}
  .dots span:nth-child(3) {{ background: #22c55e; }}
  .code-title {{ font-size: 14px; font-weight: 700; color: #93c5fd; letter-spacing: 0.8px; font-family: "SF Mono", Menlo, monospace; }}
  .code-pre {{
    padding: 20px 24px; font-family: "SF Mono", Menlo, Consolas, monospace;
    font-size: 18.5px; line-height: 1.44; color: #e2e8f0; white-space: pre-wrap; word-break: break-word;
  }}
  .pitfall-grid {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-top: 8px;
  }}
  .pitfall-item {{
    background: rgba(28, 25, 38, 0.86);
    border: 1.5px solid rgba(245, 158, 11, 0.52); border-left: 6px solid #f59e0b;
    border-radius: 14px; padding: 16px 20px; display: flex; flex-direction: column; gap: 8px;
  }}
  .pf-head {{ display: flex; align-items: center; gap: 10px; }}
  .pf-num {{
    background: rgba(245,158,11,0.24); color: #fcd34d; font-size: 12px; font-weight: 800;
    padding: 3px 9px; border-radius: 6px; letter-spacing: 0.8px; flex-shrink: 0;
  }}
  .pf-trap {{ font-size: 20px; font-weight: 800; color: #ffffff; line-height: 1.25; }}
  .pf-row {{ font-size: 17.5px; line-height: 1.34; color: #e2e8f0; }}
  .tag-bad {{
    display: inline-block; background: rgba(239,68,68,0.22); color: #fca5a5;
    font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 4px; margin-right: 6px;
  }}
  .tag-good {{
    display: inline-block; background: rgba(34,197,94,0.22); color: #86efac;
    font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 4px; margin-right: 6px;
  }}
  .pat-stack {{ display: flex; flex-direction: column; gap: 16px; margin-top: 8px; }}
  .pat-pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
  .pat-box {{ border-radius: 14px; padding: 18px 22px; }}
  .pat-good {{ background: rgba(6, 78, 59, 0.42); border: 1.5px solid rgba(52, 211, 153, 0.5); }}
  .pat-bad {{ background: rgba(127, 29, 29, 0.38); border: 1.5px solid rgba(248, 113, 113, 0.5); }}
  .pat-kicker {{ font-size: 13px; font-weight: 800; letter-spacing: 1.2px; margin-bottom: 6px; }}
  .pat-good .pat-kicker {{ color: #6ee7b7; }}
  .pat-bad .pat-kicker {{ color: #fca5a5; }}
  .pat-title {{ font-size: 22px; font-weight: 800; color: #fff; margin-bottom: 6px; }}
  .pat-desc {{ font-size: 18px; line-height: 1.35; color: #e2e8f0; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; margin-top: 6px; }}
  .kpi-card {{
    background: rgba(19, 32, 58, 0.85); border: 1.5px solid rgba(56, 189, 248, 0.4);
    border-radius: 16px; padding: 20px 22px; text-align: left;
  }}
  .kpi-val {{ font-size: 36px; font-weight: 800; color: #4ade80; margin-bottom: 4px; }}
  .kpi-lbl {{ font-size: 17px; font-weight: 700; color: #f8fafc; }}
  .kpi-sub {{ font-size: 14px; color: #94a3b8; margin-top: 4px; }}
  .footer-bar {{
    padding: 0 64px 18px 64px; flex-shrink: 0;
  }}
  .footer-inner {{
    border-top: 1px solid rgba(148,163,184,0.22); padding-top: 12px;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 18px; color: #93c5fd; font-weight: 500;
  }}
  .prog-track {{ height: 6px; width: 100%; background: rgba(255,255,255,0.08); flex-shrink: 0; }}
  .prog-fill {{ height: 100%; width: {progress_pct:.2f}%; background: linear-gradient(90deg, #3b82f6, #22c55e); }}
</style>
</head>
<body>
  <div class="gbar">
    <div style="background:#4285F4"></div>
    <div style="background:#EA4335"></div>
    <div style="background:#FBBC04"></div>
    <div style="background:#34A853"></div>
  </div>
  <div class="top-hud">
    <div class="badge-row">
      <div class="lab-pill">{esc(lab_badge)}</div>
      <div class="kicker">{esc(kicker)}</div>
    </div>
    {score_html}
  </div>
  <div class="main">
    <h1>{esc(title)}</h1>
    {sub_html}
    {body_html}
  </div>
  <div class="footer-bar">
    <div class="footer-inner">
      <span>{esc(footer)}</span>
      <span style="color:#94a3b8">Google Cloud × Northwell Health · Instructor: Imran Ahmad</span>
    </div>
  </div>
  <div class="prog-track"><div class="prog-fill"></div></div>
</body></html>
"""


def render_card_png(segment: dict, manifest: dict, progress_pct: float, out_png: Path) -> None:
    html_str = build_card_html(segment, manifest, progress_pct)
    with tempfile.TemporaryDirectory(prefix="nlcard_") as td:
        hp = Path(td) / "card.html"
        raw_png = Path(td) / "raw.png"
        hp.write_text(html_str, encoding="utf-8")
        subprocess.run(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--allow-file-access-from-files",
                f"--window-size={W},{H}",
                "--force-device-scale-factor=2",
                f"--screenshot={raw_png}",
                f"file://{hp}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        img = Image.open(raw_png).convert("RGB")
        if img.size != (W, H):
            img = img.resize((W, H), Image.Resampling.LANCZOS)
        img.save(out_png)


def clean_hud_text(s: str) -> str:
    replacements = {
        "⚠️": "",
        "⚠": "",
        "✅": "[OK] ",
        "✓": "[OK] ",
        "❌": "[X] ",
        "✕": "[X] ",
        "⏱": "",
        "📊": "",
        "🏆": "",
        "①": "1.",
        "②": "2.",
        "③": "3.",
        "④": "4.",
        "⑤": "5.",
        "→": "->",
        "—": " - ",
        "–": "-",
        "·": "|",
    }
    out = str(s or "")
    for k, v in replacements.items():
        out = out.replace(k, v)
    out = "".join(ch for ch in out if ord(ch) < 0x2600 or ch in "•▸").strip()
    while "  " in out:
        out = out.replace("  ", " ")
    return out


def prepare_annotated_stage(root: Path, segment: dict) -> Image.Image:
    """Create a 2x Retina (3728x1688) stage canvas with the screenshot and crisp callout boxes."""
    sw2, sh2 = STAGE_W * 2, STAGE_H * 2
    stage = Image.new("RGB", (sw2, sh2), (18, 28, 49))
    src = Image.open(root / "screenshots" / segment["filename"]).convert("RGB")

    # Fit screenshot cleanly inside sw2 x sh2
    scale = min(sw2 / src.width, sh2 / src.height)
    rw = max(1, round(src.width * scale))
    rh = max(1, round(src.height * scale))
    resized = src.resize((rw, rh), Image.Resampling.LANCZOS)
    ox = (sw2 - rw) // 2
    oy = (sh2 - rh) // 2
    stage.paste(resized, (ox, oy))

    callouts = segment.get("callouts", [])
    if callouts:
        overlay = Image.new("RGBA", (sw2, sh2), (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)
        f_lbl = get_font(34, bold=True)
        for c in callouts:
            nx, ny, nw, nh = c["box"]
            bx1 = round(ox + nx * rw)
            by1 = round(oy + ny * rh)
            bx2 = round(ox + (nx + nw) * rw)
            by2 = round(oy + (ny + nh) * rh)
            cname = c.get("color", "blue")
            stroke_rgb, badge_bg, badge_fg = COLORS.get(cname, COLORS["blue"])
            # Subtle tint inside highlight box + crisp double border
            odraw.rounded_rectangle(
                (bx1, by1, bx2, by2),
                radius=14,
                fill=(*stroke_rgb, 34),
                outline=(*stroke_rgb, 245),
                width=7,
            )
            odraw.rounded_rectangle(
                (bx1 - 4, by1 - 4, bx2 + 4, by2 + 4),
                radius=17,
                outline=(255, 255, 255, 190),
                width=2,
            )
            label = clean_hud_text(c.get("label", ""))
            if label:
                tb = odraw.textbbox((0, 0), label, font=f_lbl)
                tw, th = tb[2] - tb[0], tb[3] - tb[1]
                pw, ph = tw + 34, th + 20
                lx = max(16, min(sw2 - pw - 16, bx1))
                ly = by1 - ph - 10 if by1 - ph - 10 >= 14 else min(sh2 - ph - 14, by2 + 10)
                odraw.rounded_rectangle(
                    (lx, ly, lx + pw, ly + ph),
                    radius=12,
                    fill=(*badge_bg, 245),
                    outline=(*stroke_rgb, 255),
                    width=3,
                )
                odraw.text((lx + 17, ly + 8), label, font=f_lbl, fill=(*badge_fg, 255))
        stage = Image.alpha_composite(stage.convert("RGBA"), overlay).convert("RGB")
    return stage


def draw_screen_hud(
    canvas: Image.Image,
    segment: dict,
    manifest: dict,
    prog_start: float,
    prog_end: float,
    local_t: float,
) -> None:
    draw = ImageDraw.Draw(canvas)
    # 1. Top HUD bar + Google 4-color stripe
    draw.rectangle((0, 0, W, STAGE_Y), fill=HUD_BG)
    q = W // 4
    draw.rectangle((0, 0, q, 5), fill=(66, 133, 244))
    draw.rectangle((q, 0, 2 * q, 5), fill=(234, 67, 53))
    draw.rectangle((2 * q, 0, 3 * q, 5), fill=(251, 188, 4))
    draw.rectangle((3 * q, 0, W, 5), fill=(52, 168, 83))

    lab_badge = clean_hud_text(segment.get("lab_badge") or manifest.get("lab_badge", "CPIDE | LAB WALKTHROUGH"))
    f_pill = get_font(16, bold=True)
    pb = draw.textbbox((0, 0), lab_badge.upper(), font=f_pill)
    pw = pb[2] - pb[0] + 24
    draw.rounded_rectangle((28, 14, 28 + pw, 46), radius=15, fill=(24, 43, 78), outline=(56, 189, 248), width=1)
    draw.text((40, 20), lab_badge.upper(), font=f_pill, fill=(125, 211, 252))

    kicker = clean_hud_text(segment.get("kicker", "")).upper()
    is_pitfall = bool(segment.get("pitfall_banner")) or "PITFALL" in kicker or "ERROR" in kicker or "TRAP" in kicker
    k_col = (251, 191, 36) if is_pitfall else (134, 239, 172)
    draw.text((28 + pw + 16, 18), kicker, font=get_font(21, bold=True), fill=k_col)

    score_badge = clean_hud_text(segment.get("score_badge") or manifest.get("score_badge", ""))
    if score_badge:
        f_sc = get_font(17, bold=True)
        sb = draw.textbbox((0, 0), score_badge, font=f_sc)
        sw = sb[2] - sb[0] + 28
        sx = W - 28 - sw
        draw.rounded_rectangle((sx, 13, W - 28, 46), radius=16, fill=(20, 62, 42), outline=(74, 222, 128), width=2)
        draw.text((sx + 14, 19), score_badge, font=f_sc, fill=(134, 239, 172))

    # Stage subtle border
    draw.rounded_rectangle(
        (STAGE_X - 2, STAGE_Y - 2, STAGE_X + STAGE_W + 2, STAGE_Y + STAGE_H + 2),
        radius=6,
        outline=STAGE_BORDER,
        width=2,
    )

    # Prominent PITFALL TO AVOID dock along bottom of stage (never covers GCP project header!)
    pitfall_banner = clean_hud_text(segment.get("pitfall_banner", ""))
    if pitfall_banner:
        if pitfall_banner.upper().startswith("PITFALL TO AVOID:"):
            pitfall_banner = pitfall_banner[len("PITFALL TO AVOID:"):].strip()
        p_txt = f"PITFALL TO AVOID:  {pitfall_banner}"
        f_pf = fit_font(draw, p_txt, STAGE_W - 95, 22, min_sz=16, bold=True)
        by1 = STAGE_Y + STAGE_H - 52
        by2 = STAGE_Y + STAGE_H - 8
        draw.rounded_rectangle(
            (STAGE_X + 14, by1, STAGE_X + STAGE_W - 14, by2),
            radius=10,
            fill=(124, 45, 18),
            outline=(251, 191, 36),
            width=2,
        )
        # Draw crisp amber warning triangle with "!"
        tx, ty = STAGE_X + 38, (by1 + by2) // 2
        draw.polygon([(tx, ty - 12), (tx - 13, ty + 11), (tx + 13, ty + 11)], fill=(251, 191, 36))
        draw.text((tx - 3, ty - 7), "!", font=get_font(16, bold=True), fill=(15, 23, 42))
        draw.text((STAGE_X + 62, by1 + 10), p_txt, font=f_pf, fill=(254, 243, 199))

    # 2. Bottom lower-third bar + KPI badges + continuous progress bar
    bot_y = STAGE_Y + STAGE_H
    draw.rectangle((0, bot_y, W, H), fill=HUD_BG)

    kpi_badges = [clean_hud_text(b) for b in segment.get("kpi_badges", []) if clean_hud_text(b)]
    right_reserved = 40
    if kpi_badges:
        f_kpi = get_font(17, bold=True)
        kx = W - 28
        for badge in reversed(kpi_badges[:4]):
            kb = draw.textbbox((0, 0), badge, font=f_kpi)
            kw = kb[2] - kb[0] + 24
            kx -= kw
            draw.rounded_rectangle((kx, bot_y + 18, kx + kw, bot_y + 52), radius=10, fill=(22, 39, 68), outline=(59, 130, 246), width=1)
            draw.text((kx + 12, bot_y + 25), badge, font=f_kpi, fill=(191, 219, 254))
            kx -= 10
        right_reserved = W - kx + 20

    caption = clean_hud_text(segment.get("caption", ""))
    f_cap = fit_font(draw, caption, W - 40 - right_reserved, 27, min_sz=18, bold=False)
    draw.text((28, bot_y + 20), caption, font=f_cap, fill=WHITE)

    # Progress bar along bottom 6px
    prog = prog_start + (prog_end - prog_start) * local_t
    draw.rectangle((0, H - 6, W, H), fill=(26, 38, 62))
    pw_px = max(4, round(W * max(0.0, min(1.0, prog))))
    draw.rectangle((0, H - 6, pw_px, H), fill=(56, 189, 248))


def encode_static_segment(img_path: Path, duration: float, out_mp4: Path) -> None:
    fade_out = max(0.0, duration - 0.22)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-framerate", str(FPS), "-i", str(img_path),
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-t", f"{duration:.3f}",
            "-vf", f"fps={FPS},fade=t=in:st=0:d=0.22:color=0x0d1629,fade=t=out:st={fade_out:.3f}:d=0.22:color=0x0d1629,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "96k", "-shortest",
            str(out_mp4),
        ],
        check=True,
    )


def render_screen_segment(
    root: Path,
    segment: dict,
    manifest: dict,
    prog_start: float,
    prog_end: float,
    work_dir: Path,
    seg_idx: int,
    out_mp4: Path,
) -> None:
    duration = float(segment["duration"])
    stage_2x = prepare_annotated_stage(root, segment)
    zoom_cfg = segment.get("zoom")

    if not zoom_cfg:
        canvas = Image.new("RGB", (W, H), BG_DARK)
        stage_1x = stage_2x.resize((STAGE_W, STAGE_H), Image.Resampling.LANCZOS)
        canvas.paste(stage_1x, (STAGE_X, STAGE_Y))
        draw_screen_hud(canvas, segment, manifest, prog_start, prog_end, 0.5)
        still_png = work_dir / f"seg-{seg_idx:02d}.png"
        canvas.save(still_png)
        encode_static_segment(still_png, duration, out_mp4)
        return

    # Dynamic 30fps cubic-eased focal zoom inside the stationary Studio HUD!
    cx = max(0.1, min(0.9, float(zoom_cfg.get("cx", 0.5))))
    cy = max(0.1, min(0.9, float(zoom_cfg.get("cy", 0.5))))
    target_scale = max(1.15, min(2.2, float(zoom_cfg.get("scale", 1.55))))
    mode = zoom_cfg.get("mode", "in")  # "in" or "in_out"

    total_frames = max(FPS, round(duration * FPS))
    sw2, sh2 = stage_2x.size
    fade_out = max(0.0, duration - 0.22)

    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-t", f"{duration:.3f}",
            "-vf", f"fade=t=in:st=0:d=0.22:color=0x0d1629,fade=t=out:st={fade_out:.3f}:d=0.22:color=0x0d1629,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "96k", "-shortest",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None
    hold_overview = min(1.0, duration * 0.20)
    zoom_dur = min(1.35, duration * 0.28)

    for f_i in range(total_frames):
        t_sec = f_i / FPS
        local_t = f_i / max(1, total_frames - 1)
        if t_sec <= hold_overview:
            z = 1.0
        elif t_sec <= hold_overview + zoom_dur:
            u = ease_in_out_cubic((t_sec - hold_overview) / zoom_dur)
            z = 1.0 + (target_scale - 1.0) * u
        elif mode == "in_out" and t_sec >= duration - 0.9:
            u = ease_in_out_cubic((duration - t_sec) / 0.9)
            z = 1.0 + (target_scale - 1.0) * u
        else:
            z = target_scale

        crop_w = sw2 / z
        crop_h = sh2 / z
        x1 = cx * sw2 - crop_w / 2.0
        y1 = cy * sh2 - crop_h / 2.0
        x1 = max(0.0, min(sw2 - crop_w, x1))
        y1 = max(0.0, min(sh2 - crop_h, y1))
        cropped = stage_2x.crop((round(x1), round(y1), round(x1 + crop_w), round(y1 + crop_h)))
        stage_frame = cropped.resize((STAGE_W, STAGE_H), Image.Resampling.BILINEAR)

        canvas = Image.new("RGB", (W, H), BG_DARK)
        canvas.paste(stage_frame, (STAGE_X, STAGE_Y))
        draw_screen_hud(canvas, segment, manifest, prog_start, prog_end, local_t)
        proc.stdin.write(canvas.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg zoomed segment {seg_idx} failed with exit code {rc}")


def validate_manifest_compat(root: Path, manifest: dict) -> None:
    sys.path.insert(0, "/Users/iahmad/.agents/skills/create-lab-walkthrough-gcptrainer/scripts")
    from build_walkthrough_video import validate_manifest
    validate_manifest(root, manifest)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: build_nextlevel_video.py <package_dir> [video-manifest.json]")
    root = Path(sys.argv[1]).resolve()
    manifest_path = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else root / "video-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    validate_manifest_compat(root, manifest)

    work = root / "video-build"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True, exist_ok=True)

    segments = manifest["segments"]
    total_dur = sum(float(s["duration"]) for s in segments)
    elapsed = 0.0
    seg_files = []

    for idx, seg in enumerate(segments):
        dur = float(seg["duration"])
        p0 = elapsed / total_dur if total_dur else 0.0
        p1 = (elapsed + dur) / total_dur if total_dur else 1.0
        out_seg = work / f"segment-{idx:02d}.mp4"
        if seg["kind"] == "card":
            card_png = work / f"segment-{idx:02d}.png"
            render_card_png(seg, manifest, p1 * 100.0, card_png)
            encode_static_segment(card_png, dur, out_seg)
        else:
            render_screen_segment(root, seg, manifest, p0, p1, work, idx, out_seg)
        seg_files.append(out_seg)
        elapsed += dur

    concat_txt = work / "concat.txt"
    concat_txt.write_text("".join(f"file '{p}'\n" for p in seg_files), encoding="utf-8")
    out_video = root / manifest.get("output", "walkthrough-enhanced.mp4")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart",
            str(out_video),
        ],
        check=True,
    )
    shutil.rmtree(work, ignore_errors=True)
    print(f"Built {out_video} ({len(segments)} segments, {total_dur:.1f}s, 1920x980 @ 30fps)")


if __name__ == "__main__":
    main()
