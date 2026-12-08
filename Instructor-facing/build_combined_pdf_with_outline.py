#!/usr/bin/env python3
"""Build Northwell_CPIDE_Lab_Walkthroughs_Complete_Guide.pdf with a full 3-level navigable PDF Outline.

Features:
1. Sets PDF Root `/PageMode /UseOutlines` so Preview, Chrome PDF Viewer, and Acrobat automatically
   open the left-hand Outline / Bookmarks navigation pane on launch.
2. Maps every Lab, Critical Pitfalls banner, `<h2>` section/task, and `<h3>` sub-task across all 7
   walkthrough PDFs to its exact merged page number AND exact PDF Y-coordinate (`/FitH top`).
3. Renders an executive Front Matter section containing:
   - Page 1: Executive Cover & Verified 7-Lab Index (with exact page numbers & clickable GoTo links)
   - Pages 2-3: Clickable Document Outline / Table of Contents (with clickable GoTo links to every section)
   - Subsequent Front-Matter Pages: Master Pre-Lab Pitfalls Cheat Sheet (All 7 Labs)
4. Embeds a 3-level hierarchical PDF Outline (130+ bookmarks) plus in-page clickable PDF Link annotations.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import pypdf
from pypdf.annotations import Link
from pypdf.generic import Fit, NameObject

INST_DIR = Path(__file__).resolve().parent
WALK_DIR = INST_DIR / "lab-walkthroughs"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LABS = [
    {
        "num": "01",
        "module": "M1 · EL Batch",
        "dir": "lab01-loading-data-bigquery",
        "title": "Loading Data into BigQuery",
        "focus_id": "295229",
        "trainer_id": "400",
        "verified": "VERIFIED: 40 / 40",
        "pitfalls": [
            ("Write preference defaults to `Write if empty`", "Task 3 GCS load fails with `Already Exists` or overwrites Task 2 rows if set to Overwrite.", "Expand Advanced options and explicitly choose `Append to table` (`--noreplace` in `bq load`)."),
            ("Flattening `#standardSQL` onto Line 1", "Everything after `#` becomes a comment; validator stays on `Type a query to get started`.", "Keep `#standardSQL` on its own line or omit it completely (GoogleSQL is default)."),
            ("Typing `gs://` prefix in Console GCS URI field", "Format stays stuck on `Avro` and `Auto detect` checkbox never appears.", "Enter `cloud-training/OCBL013/nyc_tlc_yellow_trips_2018_subset_2.csv` without `gs://`."),
            ("Wrong Google session in multi-account Chrome", "Resources land in personal/corporate project; Qwiklabs checkpoints score `0`.", "Verify top bar shows `qwiklabs-gcp-*` and avatar shows `student-*@qwiklabs.net`."),
            ("Autodetecting money columns as `FLOAT`", "Floating-point rounding drift in financial/clinical billing totals.", "Use autodetect for bronze exploration, explicit `NUMERIC` schemas for production contracts."),
        ],
    },
    {
        "num": "02",
        "module": "M2 · CDC Replication",
        "dir": "lab02-datastream-postgresql-bigquery",
        "title": "Datastream: PostgreSQL Replication to BigQuery",
        "focus_id": "295230",
        "trainer_id": "2341",
        "verified": "VERIFIED: 100 / 100",
        "pitfalls": [
            ("Blank Region placeholder (`europe-west4` vs `europe-west1`/`us-east4`)", "Profiles created in the wrong region let CDC run but fail Checkpoint 2 (`40/50` instead of `50/50`).", "Read `default_zone` (`europe-west4-c` -> `europe-west4`) and match the 5 regional Datastream allowlist IPs (`/32`)."),
            ("Cloud SQL 2026 Wizard Defaults (`Enterprise Plus` / `PG 18` / `SSL-only`)", "Over-provisions 8 vCPU or blocks `Encryption: None` Datastream connectivity.", "Select `Enterprise` -> `Sandbox`, `PostgreSQL 14`, `2 vCPU / 10 GB`, and allow unencrypted connections."),
            ("Running `INSERT` + `PG_CREATE_LOGICAL_REPLICATION_SLOT` in one batch", "Cloud SQL Studio aborts with `cannot create logical replication slot in transaction that has performed writes`.", "Execute DDL/DML first, then run `SELECT PG_CREATE_LOGICAL_REPLICATION_SLOT(...)` in a separate query."),
            ("Leaving Connectivity on `Private connectivity` & Staleness on `15 min`", "Profile test fails without VPC peering, or CDC updates take 15 minutes to appear in BigQuery.", "Explicitly choose `IP allowlisting` and set `Staleness limit = 0 seconds`."),
            ("`Create & Start` leaving stream `Not started`", "Backfill never begins until the stream actually transitions to `Running`.", "Refresh the Streams list and click `Start` if state shows `Not started`."),
        ],
    },
    {
        "num": "03",
        "module": "M3 · BigLake Governance",
        "dir": "lab03-lakehouse-qwik-start",
        "title": "Lakehouse: Qwik Start",
        "focus_id": "295231",
        "trainer_id": "2326",
        "verified": "VERIFIED: 100 / 100",
        "pitfalls": [
            ("Granting IAM to user instead of Connection Service Account", "BigLake queries fail with `403 Access Denied` on `gs://<PROJECT_ID>/customer.csv`.", "Copy the generated `bqcx-...@gcp-sa-bigquery-condel.iam.gserviceaccount.com` ID and grant it `Storage Object Viewer`."),
            ("Connection location mismatch (`US` vs regional)", "Dataset in `US` cannot attach a regional connection (`us-central1`).", "Create both `my-connection` and `demo_dataset` in `US` multi-region."),
            ("Running `SELECT *` after applying PHI Policy Tags", "BigQuery rejects the full-table scan because restricted columns are included.", "Query allowed columns explicitly or run `SELECT * EXCEPT(address, postal_code, phone)`."),
            ("Re-uploading data instead of upgrading external table in-place", "Breaks table lineage and downstream queries.", "Upgrade `external_table` (`invoice.csv`) in-place by attaching `us.my-connection`."),
            ("Editing schema text manually during connection attachment", "Schema drift breaks Task 6 checkpoint.", "Preserve existing autodetected schema when binding the Cloud Resource connection."),
        ],
    },
    {
        "num": "04",
        "module": "M4 · ELT SQL DAGs",
        "dir": "lab04-dataform-sql-workflow",
        "title": "Create and Execute a SQL Workflow in Dataform",
        "focus_id": "295232",
        "trainer_id": "2269",
        "verified": "VERIFIED: 100 / 100",
        "pitfalls": [
            ("Executing with End-User Credentials (`403 Forbidden`)", "Google OAuth consent popup fails with `Error 403` in Qwiklabs accounts.", "Always click `Start execution -> All actions` and choose `Execute with selected service account` (Default Dataform SA)."),
            ("Missing `Service Account Token Creator` IAM Role", "Dataform SA fails token minting even after BigQuery Admin/Editor/Job User are granted.", "Grant `Service Account Token Creator` (`roles/iam.serviceAccountTokenCreator`) alongside the BigQuery roles in Task 5."),
            ("Blank Repository Region Placeholder", "Creating `quickstart-repository` in the wrong region fails the Task 1 region check.", "Match the exact lab region derived from your project's `default_zone`."),
            ("Forgetting `Initialize workspace` before creating `.sqlx` files", "Missing `workflow_settings.yaml` prevents SQLX compilation.", "Click `Initialize workspace` first, then create `definitions/quickstart-source.sqlx` and `quickstart-table.sqlx`."),
            ("Hardcoding table names instead of `${ref('quickstart-source')}`", "Dataform runs tables in parallel with no dependency edge and fails before view creation.", "Always reference upstream SQLX nodes via `${ref('quickstart-source')}`."),
        ],
    },
    {
        "num": "05",
        "module": "M5 · Serverless Spark ETL",
        "dir": "lab05-managed-spark-bigquery",
        "title": "Use Managed Spark to Load BigQuery",
        "focus_id": "295233",
        "trainer_id": "2332",
        "verified": "VERIFIED: 100 / 100",
        "pitfalls": [
            ("Private Google Access disabled on `default` subnet", "Serverless Spark executors without external IPs time out reaching GCS and BigQuery APIs.", "Enable `Private Google Access = On` on the regional `default` VPC subnet in Task 1 before submitting the batch."),
            ("Missing temporary GCS bucket for Spark-BigQuery connector", "`spark.write.format('bigquery')` fails immediately without a staging bucket.", "Create `<PROJECT_ID>-bqtemp` and pass it as `bigquery.temp.bucket`."),
            ("Forgetting to build/package the Python template distribution", "Batch submission fails with `ModuleNotFoundError: dataproc_templates`.", "Package the distribution wheel/egg and pass `--py-files` + `PYTHONPATH` per Task 3."),
            ("Wrong Spark runtime version (`2.2` vs deprecated `1.x`)", "Dependency mismatch or quota rejection in Serverless for Apache Spark.", "Specify `--version=2.2` in `gcloud dataproc batches submit pyspark`."),
            ("Region mismatch between subnet, buckets, and Spark batch", "Cross-region egress errors or Task 1/3 checkpoint failure.", "Keep subnet PGA, staging buckets, and `--region` aligned to the assigned lab region."),
        ],
    },
    {
        "num": "06",
        "module": "M5 · Streaming Dataflow + BI",
        "dir": "lab06-streaming-dataflow-dashboard",
        "title": "Creating a Streaming Data Pipeline for a Real-Time Dashboard with Dataflow",
        "focus_id": "295234",
        "trainer_id": "356",
        "verified": "VERIFIED: 100 / 100",
        "pitfalls": [
            ("Default Dataflow worker `n1-standard-4` hits project vCPU quota", "Streaming pipeline stalls at startup or fails worker autoscaling in sandbox projects.", "Expand Optional Parameters and set `Machine type = e2-medium` (with `--max_num_workers=2`)."),
            ("Wrong Flex Template (`Batch` instead of `Stream`)", "Pipeline exits after one pass instead of continuously tailing Pub/Sub / GCS stream.", "Choose `Cloud Storage Text to BigQuery (Stream)` explicitly."),
            ("JavaScript UDF function name mismatch", "Every record routes to `_error` dead-letter table and `taxirides.realtime` stays at `0 rows`.", "Set UDF function name to exact `transform` matching `udf.js`."),
            ("Forgetting to `Cancel` (not Drain) the streaming job in Task 6", "Leaves streaming workers consuming lab quota.", "Select `Stop Job -> Cancel` once streaming rows and aggregations are verified."),
            ("Looker Studio chart sort & metric aggregation defaults", "Combo chart plots `Record Count` instead of ride metrics or sorts out of chronological order.", "Bind the saved minute-level BigQuery query and sort ascending by timestamp."),
        ],
    },
    {
        "num": "07",
        "module": "M6 · Event-Driven Cloud Run",
        "dir": "lab07-cloud-run-functions-bigquery",
        "title": "Use Cloud Run Functions to Load BigQuery",
        "focus_id": "295235",
        "trainer_id": "2334",
        "verified": "PIPELINE VERIFIED (10 rows)",
        "pitfalls": [
            ("Eventarc `storage.buckets.get` HTTP 403 on Deploy", "Official Task 2 IAM omits bucket read for the Eventarc service agent; `gcloud functions deploy` fails with 403.", "Grant `roles/storage.legacyBucketReader` to `service-$PROJECT_NUMBER@gcp-sa-eventarc.iam.gserviceaccount.com` on `gs://$PROJECT_ID`."),
            ("Uploaded Filename Directly Sets Table ID (`fileName.replace('.avro','')`)", "Uploading `campaigns (1).avro` or `test-campaigns.avro` creates the wrong table name.", "Upload exact `campaigns.avro` so BigQuery creates `loadavro.campaigns`."),
            ("Forgetting `npm install` or `node --check index.js`", "Missing `package.json` modules or nano paste typo crashes Cloud Build.", "Run `npm install` and `node --check index.js` before deploying."),
            ("Legacy v1 vs Gen2 Grader Defect on Step 3 (`0/40` on Qwiklabs)", "`gcloud functions deploy --gen2` passes end-to-end (`10 rows` in `loadavro.campaigns`), while legacy grader queries v1 API.", "Verify success via active Cloud Run service + `SELECT * FROM loadavro.campaigns` returning `10 rows` (`60/100` max grader score)."),
        ],
    },
]


def norm_nospace(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for a, b in [("ﬁ", "fi"), ("ﬂ", "fl"), ("ﬀ", "ff"), ("ﬃ", "ffi"), ("ﬄ", "ffl")]:
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def clean_bookmark_title(s: str) -> str:
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = s.replace("\ufe0f", "").replace("\ufe0e", "").replace("⚠", "")
    return re.sub(r"\s+", " ", s).strip()


def extract_html_headings(html_path: Path) -> list[tuple[int, str]]:
    raw = html_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r'<(h2|h3)\b[^>]*>(.*?)</\1>|<(?:div|strong|b|h4)\b[^>]*>([^<]*Critical Pitfalls to Avoid[^<]*)</(?:div|strong|b|h4)>',
        flags=re.S | re.I,
    )
    items: list[tuple[int, str]] = []
    seen_pitfall = False
    for m in pattern.finditer(raw):
        if m.group(1):
            lvl = 2 if m.group(1).lower() == "h2" else 3
            txt = clean_bookmark_title(m.group(2))
            if txt:
                if "critical pitfalls to avoid" in txt.lower():
                    if seen_pitfall:
                        continue
                    seen_pitfall = True
                items.append((lvl, txt))
        elif m.group(3) and not seen_pitfall:
            txt = clean_bookmark_title(m.group(3))
            if txt:
                seen_pitfall = True
                items.append((2, txt))
    return items


def extract_pdf_lines(pdf_path: Path) -> tuple[int, list[list[tuple[float, str]]]]:
    reader = pypdf.PdfReader(str(pdf_path))
    pages_lines: list[list[tuple[float, str]]] = []
    for page in reader.pages:
        spans: list[tuple[float, float, str]] = []

        def vis(text, cm, tm, fd, fs):
            t = text.strip()
            if not t:
                return
            x = cm[0] * tm[4] + cm[2] * tm[5] + cm[4]
            y = cm[1] * tm[4] + cm[3] * tm[5] + cm[5]
            for sub in t.splitlines():
                s2 = sub.strip()
                if s2:
                    spans.append((y, x, s2))

        page.extract_text(visitor_text=vis)
        spans.sort(key=lambda z: (-round(z[0] / 3.5), z[1]))
        lines: list[tuple[float, str]] = []
        cur_y: float | None = None
        cur_parts: list[str] = []
        for y, _x, txt in spans:
            if cur_y is None or abs(y - cur_y) <= 5.0:
                if cur_y is None:
                    cur_y = y
                cur_parts.append(txt)
            else:
                lines.append((cur_y, "".join(cur_parts)))
                cur_y = y
                cur_parts = [txt]
        if cur_parts and cur_y is not None:
            lines.append((cur_y, "".join(cur_parts)))
        pages_lines.append(lines)
    return len(reader.pages), pages_lines


def locate_headings_in_pdf(html_path: Path, pdf_path: Path) -> tuple[int, list[dict]]:
    headings = extract_html_headings(html_path)
    npages, pages_lines = extract_pdf_lines(pdf_path)
    cur_p, cur_y = 0, 820.0
    located: list[dict] = []
    for lvl, title in headings:
        target = norm_nospace(title)
        prefix = target[: min(26, len(target))]
        found: tuple[int, float] | None = None
        for pno in range(cur_p, npages):
            lines = pages_lines[pno]
            for idx, (ly, ltxt) in enumerate(lines):
                if pno == cur_p and ly > cur_y + 2.0:
                    continue
                win = norm_nospace(ltxt + (lines[idx + 1][1] if idx + 1 < len(lines) else ""))
                if (len(target) >= 6 and target in win) or (len(prefix) >= 10 and prefix in win):
                    found = (pno, round(float(ly), 1))
                    break
            if found:
                break
        if found is None:
            found = (cur_p, max(60.0, cur_y - 24.0))
        else:
            cur_p, cur_y = found[0], found[1] - 1.5
        located.append({"level": lvl, "title": title, "rel_page": found[0], "y": found[1]})
    return npages, located


def get_video_duration_str(lab_dir: Path) -> str:
    mp4s = sorted(lab_dir.glob("*-walkthrough-enhanced.mp4"))
    if mp4s:
        try:
            out = subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp4s[0])],
                text=True,
            ).strip()
            total = float(out)
            return f"{int(total // 60)}:{int(round(total % 60)):02d}"
        except Exception:
            pass
    return "3:50"


def render_front_matter_pdf(out_pdf: Path, lab_meta: list[dict], front_page_count_guess: int) -> int:
    rows_html = []
    toc_blocks_html = []
    pitfalls_html = []

    for lm in lab_meta:
        lab = lm["lab"]
        start_page_1based = front_page_count_guess + lm["rel_start"] + 1
        end_page_1based = start_page_1based + lm["npages"] - 1
        rows_html.append(
            f"<tr>"
            f"<td style='white-space:nowrap'><b>Lab {lab['num']}</b></td>"
            f"<td>{html.escape(lab['module'])}</td>"
            f"<td><b>{html.escape(lab['title'])}</b><br>"
            f"<span style='color:#475569;font-size:8.1pt'>Trainer Prep #{lab['trainer_id']} · Focus {lab['focus_id']}</span></td>"
            f"<td><code>{html.escape(lab['verified'])}</code></td>"
            f"<td style='white-space:nowrap'>{lm['dur']}</td>"
            f"<td style='text-align:right;font-weight:700;color:#1d4ed8;white-space:nowrap'>p. {start_page_1based}</td>"
            f"</tr>"
        )

        # Build concise 2-level TOC block for each lab (Level-2 headings + page numbers)
        sec_items = []
        for h in lm["headings"]:
            if h["level"] == 2:
                hp = front_page_count_guess + lm["rel_start"] + h["rel_page"] + 1
                is_pf = "pitfall" in h["title"].lower()
                badge = " <span class='pf-pill'>PITFALLS</span>" if is_pf else ""
                sec_items.append(
                    f"<div class='toc-row'>"
                    f"<span class='toc-sec'>{html.escape(h['title'])}{badge}</span>"
                    f"<span class='toc-dots'></span>"
                    f"<span class='toc-pg'>p. {hp}</span>"
                    f"</div>"
                )
        toc_blocks_html.append(
            f"<div class='toc-lab'>"
            f"<div class='toc-lab-hdr'>"
            f"<span><b>Lab {lab['num']}: {html.escape(lab['title'])}</b> "
            f"<span style='font-weight:500;color:#475569'>({html.escape(lab['module'])})</span></span>"
            f"<span class='toc-lab-pg'>pp. {start_page_1based}–{end_page_1based}</span>"
            f"</div>"
            f"{''.join(sec_items)}"
            f"</div>"
        )

        pf_items = "".join(
            f"<li><b>{html.escape(p[0])}:</b> <span style='color:#991b1b'>{html.escape(p[1])}</span> "
            f"→ <span style='color:#065f46'><b>Fix:</b> {html.escape(p[2])}</span></li>"
            for p in lab["pitfalls"]
        )
        pitfalls_html.append(
            f"<div class='pf-box'><h3>Lab {lab['num']}: {html.escape(lab['title'])} "
            f"(Trainer #{lab['trainer_id']} · Walkthrough p. {start_page_1based})</h3><ul>{pf_items}</ul></div>"
        )

    doc_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  @page {{ size: letter; margin: 14mm 15mm; }}
  body {{ font-family: "Helvetica Neue", Arial, sans-serif; color: #1e293b; font-size: 9.5pt; line-height: 1.38; margin: 0; }}
  .hero {{ background: #0f172a; color: #fff; border-radius: 10px; padding: 16px 20px; border-top: 5px solid #3b82f6; margin-bottom: 12px; }}
  .hero h1 {{ margin: 0 0 5px 0; font-size: 19pt; color: #fff; }}
  .hero p {{ margin: 0; color: #cbd5e1; font-size: 9.2pt; line-height: 1.45; }}
  .tip-bar {{ background: #eff6ff; border: 1px solid #93c5fd; border-left: 4px solid #2563eb; border-radius: 6px; padding: 8px 12px; font-size: 8.9pt; color: #1e3a8a; margin-bottom: 10px; }}
  h2 {{ font-size: 13pt; color: #1d4ed8; border-bottom: 2px solid #3b82f6; padding-bottom: 3px; margin: 10px 0 8px 0; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.7pt; margin-bottom: 10px; }}
  th {{ background: #1d4ed8; color: #fff; text-align: left; padding: 6px 7px; }}
  td {{ border: 1px solid #cbd5e1; padding: 5.5px 7px; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .toc-grid {{ display: block; }}
  .toc-lab {{ border: 1px solid #cbd5e1; border-radius: 7px; padding: 7px 11px; margin-bottom: 8px; background: #ffffff; page-break-inside: avoid; }}
  .toc-lab-hdr {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 9.6pt; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 3px; margin-bottom: 4px; }}
  .toc-lab-pg {{ font-weight: 800; color: #1d4ed8; font-size: 8.9pt; white-space: nowrap; }}
  .toc-row {{ display: flex; align-items: baseline; font-size: 8.3pt; line-height: 1.34; color: #334155; padding: 1px 0; }}
  .toc-sec {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 84%; }}
  .toc-dots {{ flex: 1; border-bottom: 1px dotted #cbd5e1; margin: 0 6px; min-width: 12px; }}
  .toc-pg {{ font-weight: 700; color: #1e40af; white-space: nowrap; font-variant-numeric: tabular-nums; }}
  .pf-pill {{ background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; font-size: 6.8pt; font-weight: 800; padding: 0 4px; border-radius: 3px; margin-left: 4px; vertical-align: middle; }}
  .pf-box {{ background: #fffbeb; border: 1px solid #f59e0b; border-left: 4px solid #d97706; border-radius: 6px; padding: 7.5px 11px; margin-bottom: 8px; page-break-inside: avoid; }}
  .pf-box h3 {{ margin: 0 0 4px 0; font-size: 9.9pt; color: #92400e; }}
  .pf-box ul {{ margin: 0; padding-left: 16px; font-size: 8.5pt; }}
  .pf-box li {{ margin-bottom: 2.5px; }}
  code {{ font-family: "SF Mono", Menlo, monospace; font-size: 8.1pt; background: #e2e8f0; padding: 1px 4px; border-radius: 3px; }}
  .pb {{ page-break-before: always; }}
</style></head><body>
  <div class="hero">
    <div style="color:#60a5fa;font-weight:700;font-size:8.6pt;letter-spacing:1px;margin-bottom:3px">CPIDE · INTRODUCTION TO DATA ENGINEERING ON GOOGLE CLOUD</div>
    <h1>Complete Lab Walkthroughs &amp; Student Pitfalls Guide</h1>
    <p><b>Client:</b> Google / Northwell Health &nbsp;|&nbsp; <b>Delivery:</b> December 8, 2026 &nbsp;|&nbsp; <b>Instructor:</b> Imran Ahmad, PhD (imran@cloudanum.com)<br>
    <b>GCP Trainer Prep Classroom:</b> #27866 (Open Dec 8–11, 2026) &nbsp;|&nbsp; <b>Google Skills Classroom:</b> #38844 &nbsp;|&nbsp; <b>Live Tracker:</b> survey.anum.cloud</p>
  </div>
  <div class="tip-bar">
    <b>Fast PDF Navigation:</b> Use the <b>PDF Outline / Bookmarks sidebar</b> on the left (opens automatically) or click any Lab / Section row in the <b>Document Outline</b> below to jump straight to any lab, pitfall warning, task, architecture diagram, or troubleshooting section.
  </div>
  <h2>Verified Lab Suite &amp; Quick Jump Index</h2>
  <table>
    <thead><tr><th>Lab</th><th>Module / Pattern</th><th>Title &amp; IDs</th><th>Verified Status</th><th>Video</th><th style="text-align:right">Page</th></tr></thead>
    <tbody>{"".join(rows_html)}</tbody>
  </table>

  <div class="pb"></div>
  <h2>Document Outline &amp; Section-by-Section Table of Contents</h2>
  <div class="toc-grid">{"".join(toc_blocks_html)}</div>

  <div class="pb"></div>
  <h2>Master Pre-Lab Pitfalls Cheat Sheet (All 7 Labs)</h2>
  {"".join(pitfalls_html)}
</body></html>"""

    with tempfile.TemporaryDirectory(prefix="cpide_front_") as td:
        hp = Path(td) / "front.html"
        hp.write_text(doc_html, encoding="utf-8")
        subprocess.run(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_pdf}",
                f"file://{hp}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return len(pypdf.PdfReader(str(out_pdf)).pages)


def add_clickable_front_links(writer: pypdf.PdfWriter, front_pdf: Path, front_pages: int, lab_meta: list[dict]) -> int:
    """Attach clickable internal PDF GoTo Link annotations on Page 1 Index, TOC rows, and Cheat Sheet headers."""
    _, pages_lines = extract_pdf_lines(front_pdf)
    links_added = 0

    # Map normalized target text -> (abs_page_idx, fit_y)
    # 1) Page 1 (pno=0): link each Lab title row
    for lm in lab_meta:
        lab = lm["lab"]
        lab_abs_page = front_pages + lm["rel_start"]
        t_key = norm_nospace(f"Lab{lab['num']}")
        title_key = norm_nospace(lab["title"])[:18]
        for ly, ltxt in pages_lines[0]:
            nt = norm_nospace(ltxt)
            if t_key in nt or title_key in nt:
                writer.add_annotation(
                    0,
                    Link(
                        rect=(40, max(20.0, ly - 10.0), 572, min(775.0, ly + 14.0)),
                        target_page_index=lab_abs_page,
                        fit=Fit.fit_horizontally(top=780),
                    ),
                )
                links_added += 1
                break

    # 2) TOC & Pitfalls pages (pno=1..front_pages-1): link lab headers and section rows
    # Build ordered list of TOC entries (lab header + each level-2 heading)
    toc_targets: list[tuple[str, int, float]] = []
    for lm in lab_meta:
        lab = lm["lab"]
        lab_abs_page = front_pages + lm["rel_start"]
        toc_targets.append((norm_nospace(f"Lab {lab['num']}: {lab['title']}"), lab_abs_page, 780.0))
        for h in lm["headings"]:
            if h["level"] == 2:
                hp = front_pages + lm["rel_start"] + h["rel_page"]
                hy = min(785.0, h["y"] + 22.0)
                toc_targets.append((norm_nospace(h["title"]), hp, hy))

    cur_p, cur_y = 1, 800.0
    for key, dest_page, dest_y in toc_targets:
        short = key[: min(24, len(key))]
        for pno in range(cur_p, front_pages):
            matched_line = False
            for ly, ltxt in pages_lines[pno]:
                if pno == cur_p and ly > cur_y + 1.5:
                    continue
                nt = norm_nospace(ltxt)
                # stop matching TOC items once we hit the Master Pre-Lab Pitfalls page
                if "masterprelabpitfallscheatsheet" in nt:
                    break
                if len(short) >= 8 and short in nt:
                    writer.add_annotation(
                        pno,
                        Link(
                            rect=(42, max(20.0, ly - 3.0), 570, min(780.0, ly + 10.5)),
                            target_page_index=dest_page,
                            fit=Fit.fit_horizontally(top=dest_y),
                        ),
                    )
                    links_added += 1
                    cur_p, cur_y = pno, ly - 1.0
                    matched_line = True
                    break
            if matched_line:
                break

    return links_added


def build_combined_pdf() -> Path:
    lab_meta: list[dict] = []
    rel_cursor = 0
    for lab in LABS:
        ldir = WALK_DIR / lab["dir"]
        h_path = ldir / "walkthrough-student.html"
        p_path = ldir / f"lab{lab['num']}-walkthrough-student.pdf"
        npages, headings = locate_headings_in_pdf(h_path, p_path)
        lab_meta.append(
            {
                "lab": lab,
                "pdf_path": p_path,
                "npages": npages,
                "rel_start": rel_cursor,
                "headings": headings,
                "dur": get_video_duration_str(ldir),
            }
        )
        rel_cursor += npages

    front_pdf = INST_DIR / "_front_outline_temp.pdf"
    try:
        # Two-pass render so exact page numbers account for exact front-matter length
        guess = render_front_matter_pdf(front_pdf, lab_meta, front_page_count_guess=6)
        front_pages = render_front_matter_pdf(front_pdf, lab_meta, front_page_count_guess=guess)
        if front_pages != guess:
            front_pages = render_front_matter_pdf(front_pdf, lab_meta, front_page_count_guess=front_pages)

        writer = pypdf.PdfWriter()
        # Force PDF viewers to open the Outline / Bookmarks sidebar automatically!
        writer._root_object[NameObject("/PageMode")] = NameObject("/UseOutlines")

        r_front = pypdf.PdfReader(str(front_pdf))
        for p in r_front.pages:
            writer.add_page(p)

        for lm in lab_meta:
            rl = pypdf.PdfReader(str(lm["pdf_path"]))
            for p in rl.pages:
                writer.add_page(p)

        # Locate front-matter headings for precise front-matter outline bookmarks
        _, front_lines = extract_pdf_lines(front_pdf)
        toc_page = 1
        pitfalls_start_page = 2
        pitfall_box_locs: dict[str, tuple[int, float]] = {}
        for pno, lines in enumerate(front_lines):
            for ly, ltxt in lines:
                nt = norm_nospace(ltxt)
                if "documentoutlinesectionbysection" in nt:
                    toc_page = pno
                elif "masterprelabpitfallscheatsheet" in nt:
                    pitfalls_start_page = pno
                for lm in lab_meta:
                    lnum = lm["lab"]["num"]
                    if pno >= pitfalls_start_page and norm_nospace(f"Lab {lnum}:") in nt and "trainer" in nt:
                        pitfall_box_locs.setdefault(lnum, (pno, min(785.0, ly + 22.0)))

        total_bookmarks = 0
        # 1. Front Matter Hierarchical Outline
        bm_front = writer.add_outline_item(
            "00. Overview, Table of Contents & Master Pitfalls",
            0,
            fit=Fit.fit_horizontally(top=790),
        )
        total_bookmarks += 1
        writer.add_outline_item(
            "Verified 7-Lab Suite & Quick Jump Index",
            0,
            parent=bm_front,
            fit=Fit.fit_horizontally(top=790),
        )
        writer.add_outline_item(
            "Document Outline & Table of Contents",
            toc_page,
            parent=bm_front,
            fit=Fit.fit_horizontally(top=785),
        )
        bm_pf_master = writer.add_outline_item(
            "Master Pre-Lab Pitfalls Cheat Sheet (All 7 Labs)",
            pitfalls_start_page,
            parent=bm_front,
            fit=Fit.fit_horizontally(top=785),
        )
        total_bookmarks += 3
        for lm in lab_meta:
            lab = lm["lab"]
            p_pno, p_y = pitfall_box_locs.get(lab["num"], (pitfalls_start_page, 760.0))
            writer.add_outline_item(
                f"Pitfalls — Lab {lab['num']}: {lab['title']}",
                p_pno,
                parent=bm_pf_master,
                fit=Fit.fit_horizontally(top=p_y),
            )
            total_bookmarks += 1

        # 2. All 7 Labs — 3-Level Hierarchical Outline (Lab -> h2 / Pitfalls -> h3)
        for lm in lab_meta:
            lab = lm["lab"]
            lab_start = front_pages + lm["rel_start"]
            bm_lab = writer.add_outline_item(
                f"Lab {lab['num']}: {lab['title']} ({lab['module']})",
                lab_start,
                fit=Fit.fit_horizontally(top=790),
            )
            total_bookmarks += 1
            current_h2_bm = None
            for h in lm["headings"]:
                abs_p = lab_start + h["rel_page"]
                top_y = min(790.0, max(60.0, h["y"] + 22.0))
                title = h["title"]
                if "pitfall" in title.lower() and not title.startswith("[PITFALLS]"):
                    title = f"[PITFALLS] {title}"
                if h["level"] == 2 or current_h2_bm is None:
                    current_h2_bm = writer.add_outline_item(
                        title,
                        abs_p,
                        parent=bm_lab,
                        fit=Fit.fit_horizontally(top=top_y),
                    )
                    total_bookmarks += 1
                else:
                    writer.add_outline_item(
                        title,
                        abs_p,
                        parent=current_h2_bm,
                        fit=Fit.fit_horizontally(top=top_y),
                    )
                    total_bookmarks += 1

        # 3. Attach clickable GoTo links across Front Matter Index & TOC
        links_added = add_clickable_front_links(writer, front_pdf, front_pages, lab_meta)

        out_pdf = INST_DIR / "Northwell_CPIDE_Lab_Walkthroughs_Complete_Guide.pdf"
        with open(out_pdf, "wb") as fh:
            writer.write(fh)

        print(
            f"Built {out_pdf.name}: {len(writer.pages)} pages "
            f"({front_pages} front + {rel_cursor} lab pages), "
            f"{total_bookmarks} hierarchical outline bookmarks, "
            f"{links_added} clickable TOC/Index links, PageMode=/UseOutlines"
        )
        return out_pdf
    finally:
        front_pdf.unlink(missing_ok=True)


if __name__ == "__main__":
    build_combined_pdf()
