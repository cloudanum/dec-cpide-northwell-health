#!/usr/bin/env python3
"""Build M00_CPIDE_Northwell_Title_and_Agenda_Roadmap.pptx + .pdf for Dec 8, 2026 CPIDE delivery.

Visually verified zero-overlap edition:
Slide 1: Dark-navy Executive Title & 4-QR Onboarding Hub:
  1. Google Check-In (Dec 8-77692)
  2. Cohort Survey & Live Lab Tracker (https://survey.anum.cloud)
  3. Course GitHub & Lab Walkthroughs (https://github.com/cloudanum/dec-cpide-northwell-health)
  4. Instructor LinkedIn — Imran Ahmad, PhD (https://www.linkedin.com/in/cloudanum)

Slide 2: Full-Day Agenda & End-to-End Concept Roadmap (M0 -> M7 + Labs 01 -> 07).
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
import pptx
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

SLIDES_DIR = Path(__file__).resolve().parent
QR_DIR = SLIDES_DIR / "assets"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CHECKIN_URL = "https://docs.google.com/forms/d/e/1FAIpQLSeluwTkhuq7YxgHYVNHlzBSqjCLaHVOjE5ARh71moUpd-J53Q/viewform?usp=pp_url?usp=pp_url&entry.341732991=Dec%208-77692"
SURVEY_URL = "https://survey.anum.cloud"
GITHUB_URL = "https://github.com/cloudanum/dec-cpide-northwell-health"
LINKEDIN_URL = "https://www.linkedin.com/in/cloudanum"
CLASSROOM_URL = "https://www.skills.google/ilt/classrooms/38844/focuses/295229"


def rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def add_rect(slide, x, y, w, h, fill_hex, line_hex=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = 0.06
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill_hex)
    if line_hex:
        sh.line.color.rgb = rgb(line_hex)
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_google_bar(slide, height=0.07):
    cols = ["#4285F4", "#EA4335", "#FBBC04", "#34A853"]
    w = 13.333 / 4.0
    for i, c in enumerate(cols):
        add_rect(slide, i * w, 0.0, w + 0.01, height, c)


def add_textbox(slide, x, y, w, h, text="", font_size=12, bold=False, color="#FFFFFF", align=PP_ALIGN.LEFT, font_name="Arial"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = str(text).split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = ln
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return tb, tf


def render_roadmap_diagram_png(out_png: Path) -> Path:
    """Render a razor-sharp 3600x944 (2x Retina) Concept Progression Roadmap PNG."""
    html_doc = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1800px; height: 472px; overflow: hidden; background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
  }
  .board {
    width: 1800px; height: 472px; background: #ffffff;
    border: 2px solid #cbd5e1; border-radius: 18px; padding: 15px 20px 15px 20px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .spine-hdr {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 9px; border-bottom: 1.5px solid #e2e8f0;
  }
  .spine-title {
    font-size: 14.5px; font-weight: 800; letter-spacing: 1.1px; color: #1e3a8a; text-transform: uppercase;
  }
  .spine-legend {
    display: flex; gap: 16px; font-size: 12.8px; font-weight: 700; color: #475569;
  }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; }
  .stages {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 14px; align-items: stretch; flex: 1; margin-top: 11px;
  }
  .stage {
    border-radius: 14px; padding: 12px 13px; display: flex; flex-direction: column; justify-content: space-between;
    position: relative; border: 2px solid;
  }
  .stage:not(:last-child)::after {
    content: "➜"; position: absolute; right: -13px; top: 44%;
    font-size: 17px; font-weight: 900; color: #475569; z-index: 5;
    background: #fff; border: 1.5px solid #cbd5e1; border-radius: 50%; width: 22px; height: 22px;
    display: flex; align-items: center; justify-content: center;
  }
  .mod-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
  .mod-pill {
    font-size: 12px; font-weight: 800; padding: 3px 9px; border-radius: 999px; color: #fff; letter-spacing: 0.5px;
  }
  .pat-tag { font-size: 10.5px; font-weight: 800; letter-spacing: 0.5px; text-transform: uppercase; }
  .st-title { font-size: 16.5px; font-weight: 800; color: #0f172a; line-height: 1.2; margin-bottom: 7px; }
  .st-list { list-style: none; display: flex; flex-direction: column; gap: 5px; flex: 1; }
  .st-list li {
    font-size: 12.5px; line-height: 1.32; color: #334155; padding-left: 13px; position: relative;
  }
  .st-list li::before { content: "•"; position: absolute; left: 0; font-weight: 900; color: #2563eb; }
  code {
    font-family: "SF Mono", Menlo, monospace; font-size: 11.2px; font-weight: 700;
    background: rgba(15,23,42,0.08); padding: 1px 4px; border-radius: 4px; color: #0f172a;
  }
  .svc-chips { display: flex; flex-wrap: wrap; gap: 4px; margin: 8px 0; }
  .chip {
    font-size: 10.8px; font-weight: 700; padding: 2px 7px; border-radius: 5px;
    background: rgba(255,255,255,0.92); border: 1px solid rgba(15,23,42,0.16); color: #0f172a;
  }
  .lab-box {
    border-radius: 9px; padding: 7px 9px; font-size: 11.8px; line-height: 1.25; font-weight: 700;
    background: #0f172a; color: #f8fafc;
  }
  .lab-box span { color: #38bdf8; display: block; font-size: 10.2px; text-transform: uppercase; letter-spacing: 0.7px; margin-bottom: 2px; }
  .decision-bar {
    margin-top: 10px; background: #0f172a; color: #f8fafc; border-radius: 10px;
    padding: 8px 16px; display: flex; justify-content: space-between; align-items: center; font-size: 12.6px;
  }
  .decision-bar b { color: #38bdf8; }
</style></head>
<body>
<div class="board">
  <div class="spine-hdr">
    <div class="spine-title">End-to-End Google Cloud Data Engineering Concept Progression (M0 → M7)</div>
    <div class="spine-legend">
      <span><i class="dot" style="background:#2563eb"></i>Ingest &amp; Replicate</span>
      <span><i class="dot" style="background:#0d9488"></i>Governed Lakehouse</span>
      <span><i class="dot" style="background:#7c3aed"></i>SQL ELT (Dataform)</span>
      <span><i class="dot" style="background:#d97706"></i>Spark &amp; Beam ETL</span>
      <span><i class="dot" style="background:#16a34a"></i>Eventarc &amp; Orchestration</span>
    </div>
  </div>

  <div class="stages">
    <div class="stage" style="background:#eff6ff;border-color:#3b82f6">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#2563eb">M0 – M1</span>
          <span class="pat-tag" style="color:#1d4ed8">FOUNDATIONS</span>
        </div>
        <div class="st-title">DE Lifecycle &amp; Serverless Warehouse</div>
        <ul class="st-list">
          <li>Source → Ingest → Store → Transform → Serve</li>
          <li>Decoupled storage (Colossus) &amp; compute (Dremel)</li>
          <li>Discovery, lineage &amp; Dataplex governance</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">Cloud Storage</span><span class="chip">BigQuery</span><span class="chip">Dataplex</span></div>
        <div class="lab-box"><span>HANDS-ON LAB 01</span>Load CSV, GCS Append &amp; CTAS into BigQuery</div>
      </div>
    </div>

    <div class="stage" style="background:#eef2ff;border-color:#6366f1">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#4f46e5">M2</span>
          <span class="pat-tag" style="color:#4338ca">CDC REPLICATION</span>
        </div>
        <div class="st-title">Database Migration &amp; Change Capture</div>
        <ul class="st-list">
          <li>Operational OLTP → analytical OLAP sync</li>
          <li>Log-based WAL CDC (<code>pgoutput</code> slots)</li>
          <li>Upsert/Merge with <code>0s</code> staleness watermarks</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">Cloud SQL</span><span class="chip">Datastream</span><span class="chip">Analytics Hub</span></div>
        <div class="lab-box"><span>HANDS-ON LAB 02</span>Datastream PostgreSQL CDC → BigQuery</div>
      </div>
    </div>

    <div class="stage" style="background:#f0fdfa;border-color:#14b8a6">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#0d9488">M3</span>
          <span class="pat-tag" style="color:#0f766e">EL &amp; LAKEHOUSE</span>
        </div>
        <div class="st-title">Extract &amp; Load + Governed BigLake</div>
        <ul class="st-list">
          <li>Batch load jobs, DTS &amp; Storage Write API</li>
          <li>Query open lake files in place via delegated SA</li>
          <li>Column-level PHI Policy Tag enforcement</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">BigLake</span><span class="chip">Cloud Resource SA</span><span class="chip">Policy Tags</span></div>
        <div class="lab-box"><span>HANDS-ON LAB 03</span>Lakehouse Qwik Start &amp; Column Security</div>
      </div>
    </div>

    <div class="stage" style="background:#f5f3ff;border-color:#8b5cf6">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#7c3aed">M4</span>
          <span class="pat-tag" style="color:#6d28d9">ELT PATTERN</span>
        </div>
        <div class="st-title">In-Warehouse SQL &amp; Dataform DAGs</div>
        <ul class="st-list">
          <li>Land raw Bronze → transform inside BigQuery</li>
          <li>Declarative SQLX <code>${ref()}</code> dependency graph</li>
          <li>Git workspaces, assertions &amp; service accounts</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">Dataform SQLX</span><span class="chip">Compiled DAG</span><span class="chip">IAM Token SA</span></div>
        <div class="lab-box"><span>HANDS-ON LAB 04</span>Build &amp; Execute a SQL Workflow in Dataform</div>
      </div>
    </div>

    <div class="stage" style="background:#fffbeb;border-color:#f59e0b">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#d97706">M5</span>
          <span class="pat-tag" style="color:#b45309">BATCH &amp; STREAM ETL</span>
        </div>
        <div class="st-title">Serverless Spark &amp; Streaming Dataflow</div>
        <ul class="st-list">
          <li>Transform <em>before</em> BigQuery for code &amp; streams</li>
          <li>Zero-cluster Serverless PySpark templates</li>
          <li>Continuous Beam streaming UDFs → live BI</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">Managed Spark</span><span class="chip">Dataflow Beam</span><span class="chip">Looker Studio</span></div>
        <div class="lab-box"><span>LABS 05 &amp; 06</span>Serverless Spark Load + Streaming Dashboard</div>
      </div>
    </div>

    <div class="stage" style="background:#f0fdf4;border-color:#22c55e">
      <div>
        <div class="mod-row">
          <span class="mod-pill" style="background:#16a34a">M6 – M7</span>
          <span class="pat-tag" style="color:#15803d">AUTOMATION</span>
        </div>
        <div class="st-title">Event-Driven &amp; DAG Orchestration</div>
        <ul class="st-list">
          <li>File-drop triggers via Eventarc + Cloud Run Gen2</li>
          <li>Cloud Scheduler &amp; Cloud Workflows chaining</li>
          <li>Cross-system DAGs with Cloud Composer (Airflow)</li>
        </ul>
      </div>
      <div>
        <div class="svc-chips"><span class="chip">Eventarc</span><span class="chip">Cloud Run Fn</span><span class="chip">Cloud Composer</span></div>
        <div class="lab-box"><span>HANDS-ON LAB 07</span>Cloud Run Gen2 Function Avro → BigQuery</div>
      </div>
    </div>
  </div>

  <div class="decision-bar">
    <span><b>Architecture Decision Guide:</b></span>
    <span><b>EL</b> = Schema-ready files → BigQuery/BigLake</span>
    <span>•</span>
    <span><b>CDC</b> = Live OLTP DB → Datastream</span>
    <span>•</span>
    <span><b>ELT</b> = SQL transforms → Dataform</span>
    <span>•</span>
    <span><b>ETL</b> = Heavy code / stream → Spark / Dataflow</span>
    <span>•</span>
    <span><b>Automation</b> = Eventarc / Composer</span>
  </div>
</div>
</body></html>"""
    with tempfile.TemporaryDirectory(prefix="roadmap_") as td:
        hp = Path(td) / "roadmap.html"
        hp.write_text(html_doc, encoding="utf-8")
        subprocess.run(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1800,472",
                "--force-device-scale-factor=2",
                f"--screenshot={out_png}",
                f"file://{hp}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return out_png


def build_deck() -> tuple[Path, Path]:
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.50)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: EXECUTIVE TITLE & 4-QR ONBOARDING HUB (DARK NAVY THEME)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_rect(s1, 0, 0, 13.333, 7.50, "#0F172A")
    add_google_bar(s1, 0.08)

    # Eyebrow pill (wide enough for 1 single line!) + Event Date/Time
    add_rect(s1, 0.45, 0.26, 5.15, 0.31, "#1E293B", "#3B82F6", 1.0, rounded=True)
    add_textbox(
        s1, 0.45, 0.29, 5.15, 0.26,
        "GOOGLE CLOUD  ×  ROI TRAINING  ×  NORTHWELL HEALTH",
        font_size=10.0, bold=True, color="#60A5FA", align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1, 6.10, 0.29, 6.78, 0.26,
        "Tuesday, December 8, 2026   |   09:00 AM – 05:00 PM ET   |   Classroom 38844",
        font_size=11.0, bold=True, color="#CBD5E1", align=PP_ALIGN.RIGHT,
    )

    # Course Code Badge on top-right
    add_rect(s1, 11.15, 0.72, 1.73, 1.18, "#172554", "#3B82F6", 1.5, rounded=True)
    add_textbox(s1, 11.15, 0.80, 1.73, 0.48, "CPIDE", font_size=23, bold=True, color="#60A5FA", align=PP_ALIGN.CENTER)
    add_textbox(s1, 11.15, 1.30, 1.73, 0.48, "T-IDEGC-B\n7 Labs · Open 3 Days", font_size=9.5, bold=True, color="#CBD5E1", align=PP_ALIGN.CENTER)

    # Main Title & Subtitle
    add_textbox(
        s1, 0.45, 0.70, 10.50, 0.62,
        "Introduction to Data Engineering on Google Cloud",
        font_size=28, bold=True, color="#FFFFFF",
    )
    add_textbox(
        s1, 0.45, 1.36, 10.50, 0.54,
        "Designing Reliable Batch EL, Operational CDC, Governed BigLake, Dataform ELT, Serverless Spark, Streaming Dataflow & Eventarc Pipelines",
        font_size=13.0, bold=False, color="#94A3B8",
    )

    # Left Column: Instructor & Classroom Ground Rules Card
    add_rect(s1, 0.45, 2.12, 4.22, 4.78, "#162238", "#334155", 1.2, rounded=True)
    add_rect(s1, 0.47, 2.12, 4.18, 0.07, "#4285F4")

    add_textbox(s1, 0.63, 2.28, 3.86, 0.24, "YOUR INSTRUCTOR", font_size=9.8, bold=True, color="#60A5FA")
    add_textbox(s1, 0.63, 2.51, 3.86, 0.34, "Imran Ahmad, PhD", font_size=18.5, bold=True, color="#FFFFFF")
    add_textbox(s1, 0.63, 2.86, 3.86, 0.24, "imran@cloudanum.com  |  ROI Training", font_size=10.5, bold=True, color="#93C5FD")

    _, tf_bio = add_textbox(
        s1, 0.63, 3.16, 3.86, 1.62,
        "• Google Cloud Authorized Trainer & Certified Professional Data Engineer",
        font_size=10.0, color="#E2E8F0",
    )
    for line in [
        "• 20+ yrs architecting petabyte data platforms & distributed pipelines; Visiting Professor, uOttawa",
        "• Packt Author: 30 Agents Every AI Engineer Must Build (2026) & 50 Algorithms Every Programmer Should Know",
    ]:
        p = tf_bio.add_paragraph()
        p.space_before = Pt(5)
        r = p.add_run()
        r.text = line
        r.font.name = "Arial"
        r.font.size = Pt(10.0)
        r.font.color.rgb = rgb("#E2E8F0")

    add_rect(s1, 0.63, 4.86, 3.86, 0.02, "#334155")
    add_textbox(s1, 0.63, 4.96, 3.86, 0.24, "WORKSHOP GROUND RULES & LAB ACCESS", font_size=9.8, bold=True, color="#34D399")
    _, tf_rules = add_textbox(
        s1, 0.63, 5.22, 3.86, 1.54,
        "• Classroom 38844: skills.google/ilt/classrooms/38844",
        font_size=9.8, color="#CBD5E1",
    )
    for line in [
        "• Incognito Window Only: Sign in strictly with temporary student-*@qwiklabs.net credentials",
        "• Zero Real PHI: Use only lab datasets & synthetic schemas",
        "• Extended Practice: Trainer Prep labs open Dec 8 – Dec 11",
    ]:
        p = tf_rules.add_paragraph()
        p.space_before = Pt(4)
        r = p.add_run()
        r.text = line
        r.font.name = "Arial"
        r.font.size = Pt(9.8)
        r.font.color.rgb = rgb("#CBD5E1")

    # Right 2x2 QR Onboarding Hub (generous spacing, zero text wrapping collisions!)
    qr_cards = [
        {
            "col": 0, "row": 0,
            "accent": "#4285F4",
            "step": "STEP 1 · ATTENDANCE",
            "title": "Google Check-In",
            "desc": "Scan first to register today's class attendance.",
            "addr_label": "Event ID: Dec 8-77692",
            "addr_sub": "Google Attendance Form (Click or Scan)",
            "url": CHECKIN_URL,
            "qr": QR_DIR / "qr_google_checkin.png",
        },
        {
            "col": 1, "row": 0,
            "accent": "#34A853",
            "step": "STEP 2 · COHORT TRACKER",
            "title": "Survey & Lab Tracker",
            "desc": "Share background & mark Labs 01–07 progress live.",
            "addr_label": "https://survey.anum.cloud",
            "addr_sub": "17 Northwell seats + live 'Help needed?' alerts",
            "url": SURVEY_URL,
            "qr": QR_DIR / "qr_survey.png",
        },
        {
            "col": 0, "row": 1,
            "accent": "#FBBC04",
            "step": "STEP 3 · COURSE REPOSITORY",
            "title": "Course GitHub",
            "desc": "All 7 illustrated PDFs, 1080p demo videos & pitfalls.",
            "addr_label": "github.com/cloudanum/\ndec-cpide-northwell-health",
            "addr_sub": "Public repo + interactive HTML5 Demo Studio",
            "url": GITHUB_URL,
            "qr": QR_DIR / "qr_github.png",
        },
        {
            "col": 1, "row": 1,
            "accent": "#38BDF8",
            "step": "STEP 4 · STAY CONNECTED",
            "title": "Instructor LinkedIn",
            "desc": "Architecture articles, AI/Data guides & post-class Q&A.",
            "addr_label": "linkedin.com/in/cloudanum",
            "addr_sub": "Imran Ahmad, PhD",
            "url": LINKEDIN_URL,
            "qr": QR_DIR / "qr_linkedin.png",
        },
    ]

    gx0, gy0 = 4.86, 2.12
    cw, ch = 3.92, 2.30
    gap_x, gap_y = 0.18, 0.18

    for card in qr_cards:
        cx = gx0 + card["col"] * (cw + gap_x)
        cy = gy0 + card["row"] * (ch + gap_y)

        add_rect(s1, cx, cy, cw, ch, "#162238", card["accent"], 1.4, rounded=True)
        add_rect(s1, cx + 0.02, cy, cw - 0.04, 0.07, card["accent"])

        # Crisp white QR container
        q_box_x, q_box_y, q_box_sz = cx + 0.14, cy + 0.32, 1.66
        add_rect(s1, q_box_x, q_box_y, q_box_sz, q_box_sz, "#FFFFFF", "#E2E8F0", 0.75, rounded=True)
        pic = s1.shapes.add_picture(str(card["qr"]), Inches(q_box_x + 0.06), Inches(q_box_y + 0.06), Inches(q_box_sz - 0.12), Inches(q_box_sz - 0.12))
        pic.click_action.hyperlink.address = card["url"]

        tx = cx + 1.88
        tw = cw - 1.96
        add_textbox(s1, tx, cy + 0.17, tw, 0.22, card["step"], font_size=8.6, bold=True, color=card["accent"])
        add_textbox(s1, tx, cy + 0.39, tw, 0.30, card["title"], font_size=13.2, bold=True, color="#FFFFFF")
        add_textbox(s1, tx, cy + 0.71, tw, 0.48, card["desc"], font_size=9.5, bold=False, color="#CBD5E1")

        # Clickable high-contrast URL pill box (hyperlink attached to pill shape so bright cyan text color is preserved!)
        is_two_line = "\n" in card["addr_label"]
        pill_h = 0.46 if is_two_line else 0.34
        url_pill = add_rect(s1, tx, cy + 1.25, tw - 0.04, pill_h, "#0B1221", card["accent"], 1.0, rounded=True)
        url_pill.click_action.hyperlink.address = card["url"]
        tb_u, _ = add_textbox(
            s1, tx + 0.04, cy + (1.27 if is_two_line else 1.30), tw - 0.12, pill_h - 0.04,
            card["addr_label"], font_size=8.9 if is_two_line else 9.6, bold=True, color="#7DD3FC",
        )
        tb_u.click_action.hyperlink.address = card["url"]

        add_textbox(s1, tx, cy + 1.80, tw, 0.32, card["addr_sub"], font_size=8.3, bold=False, color="#94A3B8")

    # Footer
    add_rect(s1, 0.45, 7.06, 12.43, 0.015, "#334155")
    add_textbox(
        s1, 0.45, 7.12, 9.80, 0.26,
        "CPIDE: Introduction to Data Engineering on Google Cloud  |  Northwell Health  |  Instructor: Imran Ahmad, PhD  |  Classroom 38844",
        font_size=9.5, color="#94A3B8",
    )
    add_textbox(s1, 10.80, 7.12, 2.08, 0.26, "M00  |  Slide 1 of 2", font_size=9.5, bold=True, color="#60A5FA", align=PP_ALIGN.RIGHT)

    s1.notes_slide.notes_text_frame.text = (
        "Welcome Northwell Health engineers! Give everyone 2 minutes right at 9:00 AM to scan: "
        "(1) Google Check-In (Event Dec 8-77692), (2) https://survey.anum.cloud to fill out their background row and keep open all day as our live Lab 01-07 tracker, "
        "(3) Course GitHub (https://github.com/cloudanum/dec-cpide-northwell-health) with all 7 illustrated PDFs, 1080p demo videos, and pitfalls guides, and "
        "(4) LinkedIn (https://www.linkedin.com/in/cloudanum)."
    )

    # =========================================================================
    # SLIDE 2: OVERVIEW OF AGENDA & CONCEPT PROGRESSION ROADMAP (LIGHT EXECUTIVE)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_rect(s2, 0, 0, 13.333, 7.50, "#F8FAFC")
    add_google_bar(s2, 0.08)

    add_textbox(
        s2, 0.45, 0.16, 8.80, 0.24,
        "NORTHWELL HEALTH CPIDE   |   M00 – M07   |   CURRICULUM ARCHITECTURE & FULL-DAY SCHEDULE",
        font_size=9.5, bold=True, color="#1D4ED8",
    )
    add_rect(s2, 10.15, 0.14, 2.73, 0.27, "#DBEAFE", "#3B82F6", 0.8, rounded=True)
    add_textbox(s2, 10.15, 0.17, 2.73, 0.22, "CONCEPT ROADMAP & AGENDA", font_size=9.2, bold=True, color="#1E40AF", align=PP_ALIGN.CENTER)

    # Single-line crisp title + subtitle (zero overlap!)
    add_textbox(
        s2, 0.45, 0.43, 12.43, 0.40,
        "Course Agenda & Concept Roadmap: From Raw Sources to Automated Pipelines",
        font_size=20.0, bold=True, color="#0F172A",
    )
    add_textbox(
        s2, 0.45, 0.84, 12.43, 0.28,
        "Eight modules (M0–M7) and seven hands-on labs (open 3 days) progressing across EL, CDC, Governed Lakehouse, SQL ELT, Spark/Beam ETL, and Eventarc.",
        font_size=11.0, color="#475569",
    )

    # Render & place crisp 2x Retina Roadmap PNG (y=1.18, h=3.26, w=12.43)
    roadmap_png = QR_DIR / "cpide_concept_roadmap.png"
    render_roadmap_diagram_png(roadmap_png)
    s2.shapes.add_picture(str(roadmap_png), Inches(0.45), Inches(1.18), Inches(12.43), Inches(3.26))

    # Bottom Half: Morning vs Afternoon Schedule Cards (y=4.54..6.98)
    add_rect(s2, 0.45, 4.54, 6.10, 2.42, "#FFFFFF", "#CBD5E1", 1.2, rounded=True)
    add_rect(s2, 0.47, 4.54, 6.06, 0.06, "#2563EB")
    add_textbox(s2, 0.62, 4.64, 5.80, 0.24, "MORNING (09:00 AM – 12:40 PM ET) · INGESTION, CDC & LAKEHOUSE", font_size=9.8, bold=True, color="#1D4ED8")

    morning_rows = [
        ("09:00 – 09:15", "M00: Welcome, Check-In, survey.anum.cloud & Classroom 38844"),
        ("09:15 – 10:15", "M01: DE Lifecycle, BigQuery Architecture & TB-Scale Demo"),
        ("10:15 – 10:30", "Morning Break (15 min)"),
        ("10:30 – 11:00", "Lab 01: Loading Data into BigQuery (CSV, GCS Append & CTAS)"),
        ("11:00 – 12:05", "M02 & M03: Datastream CDC + EL & BigLake (+ Bonus Lab 02)"),
        ("12:05 – 12:40", "Lab 03: Lakehouse Qwik Start (Delegated SA & Policy Tags)"),
    ]
    ry = 4.94
    for tm, desc in morning_rows:
        is_lab = desc.startswith("Lab")
        is_brk = "Break" in desc
        if is_lab:
            add_rect(s2, 0.58, ry - 0.02, 5.84, 0.28, "#EFF6FF", "#BFDBFE", 0.6, rounded=True)
        add_textbox(s2, 0.63, ry, 1.15, 0.24, tm, font_size=8.9, bold=True, color="#1E40AF" if is_lab else "#475569")
        add_textbox(s2, 1.78, ry, 4.60, 0.24, desc, font_size=9.0, bold=is_lab, color="#0F172A" if not is_brk else "#64748B")
        ry += 0.33

    add_rect(s2, 6.78, 4.54, 6.10, 2.42, "#FFFFFF", "#CBD5E1", 1.2, rounded=True)
    add_rect(s2, 6.80, 4.54, 6.06, 0.06, "#16A34A")
    add_textbox(s2, 6.95, 4.64, 5.80, 0.24, "AFTERNOON (12:40 PM – 05:00 PM ET) · ELT, SPARK/BEAM ETL & AUTOMATION", font_size=9.6, bold=True, color="#15803D")

    afternoon_rows = [
        ("12:40 – 13:25", "Lunch Break (45 min)"),
        ("13:25 – 14:10", "M04: ELT Pipeline Pattern — BigQuery SQL & Dataform DAGs"),
        ("14:10 – 14:40", "Lab 04: Create & Execute a SQL Workflow in Dataform"),
        ("14:40 – 15:25", "M05: ETL Pattern — Managed Spark & Streaming Dataflow"),
        ("15:25 – 16:25", "Break (15m) + Lab 06: Streaming Dataflow Dashboard (+ Lab 05)"),
        ("16:25 – 17:00", "M06 & M07: Eventarc, Cloud Run & Composer, Lab 07 & Eval"),
    ]
    ry = 4.94
    for tm, desc in afternoon_rows:
        is_lab = "Lab 04:" in desc or "Lab 06:" in desc
        is_brk = "Lunch Break" in desc
        if is_lab:
            add_rect(s2, 6.91, ry - 0.02, 5.84, 0.28, "#F0FDF4", "#BBF7D0", 0.6, rounded=True)
        add_textbox(s2, 6.96, ry, 1.15, 0.24, tm, font_size=8.9, bold=True, color="#15803D" if is_lab else "#475569")
        add_textbox(s2, 8.11, ry, 4.60, 0.24, desc, font_size=9.0, bold=is_lab, color="#0F172A" if not is_brk else "#64748B")
        ry += 0.33

    # Footer
    add_rect(s2, 0.45, 7.05, 12.43, 0.015, "#CBD5E1")
    add_textbox(
        s2, 0.45, 7.10, 10.30, 0.26,
        "Live Tracker: survey.anum.cloud   |   GitHub & Walkthroughs: github.com/cloudanum/dec-cpide-northwell-health   |   LinkedIn: linkedin.com/in/cloudanum",
        font_size=9.4, bold=True, color="#334155",
    )
    add_textbox(s2, 10.80, 7.10, 2.08, 0.26, "M00  |  Slide 2 of 2", font_size=9.5, bold=True, color="#1D4ED8", align=PP_ALIGN.RIGHT)

    s2.notes_slide.notes_text_frame.text = (
        "Walk Northwell Health engineers left-to-right across the 6-stage Concept Progression Spine first so they see ONE coherent data platform rather than isolated GCP tools: "
        "M1 Foundations/BigQuery (Lab 01) -> M2 Operational CDC with Datastream (Lab 02) -> M3 EL & Governed BigLake with Column Policy Tags (Lab 03) -> "
        "M4 Declarative SQLX ELT with Dataform (Lab 04) -> M5 Batch Serverless Spark & Streaming Dataflow ETL to Looker Studio (Labs 05 & 06) -> "
        "M6-M7 Event-Driven Automation with Eventarc/Cloud Run & Cloud Composer (Lab 07). Remind students all 7 labs remain open for 3 days!"
    )

    out_pptx = SLIDES_DIR / "M00_CPIDE_Northwell_Title_and_Agenda_Roadmap.pptx"
    prs.save(out_pptx)

    out_pdf = SLIDES_DIR / "M00_CPIDE_Northwell_Title_and_Agenda_Roadmap.pdf"
    soffice = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if Path(soffice).exists():
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(SLIDES_DIR), str(out_pptx)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    return out_pptx, out_pdf


if __name__ == "__main__":
    pptx_path, pdf_path = build_deck()
    print("Saved PPTX:", pptx_path)
    print("PDF exists:", pdf_path.exists(), pdf_path)
