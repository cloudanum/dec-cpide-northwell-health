# Northwell Health CPIDE — Classroom, Survey & Next-Level Lab Walkthroughs

**Course:** CPIDE — Introduction to Data Engineering on Google Cloud (`T-IDEGC-B`)  
**Client:** Google / Northwell Health (17 Enrolled Engineers — Classroom `38844`)  
**Trainer:** Imran Ahmad (`imran@cloudanum.com`)  
**Delivery:** Tuesday, December 8, 2026, 9:00 AM–5:00 PM US/Eastern  
**Trainer Prep Classroom:** [27866](https://gcptrainerprep.qwiklabs.com/classrooms/27866) *(Open Dec 8, 9:00 AM EST – Dec 11, 5:00 PM EST)*  
**Source Classroom:** [Google Skills Classroom 38844](https://www.skills.google/ilt/classrooms/38844/focuses/295229) · [End-of-Day Evaluation](https://www.skills.google/classrooms/38844/course_surveys/google-cloud-learning-evaluation-tga)  
**Cohort Survey & Live Lab Tracker:** https://survey.anum.cloud ([Google Sheet](https://docs.google.com/spreadsheets/d/1R11YTzG6v20U2Q1mUC8AA96xO67gPvzy_AJyoVVFfzc/edit?usp=sharing) · [Lab-Progress-Tracker.xlsx](../Lab-Progress-Tracker.xlsx))  
**Interactive Classroom Demo Studio (HTML5 Video Chapters + Animated SVGs + Pitfalls Briefing):** [Northwell_CPIDE_Interactive_Lab_Demo_Studio.html](../Northwell_CPIDE_Interactive_Lab_Demo_Studio.html)  
**Consolidated Master Lab Walkthrough & Pitfalls Guide (137 pp, Bookmarked PDF):** [Northwell_CPIDE_Lab_Walkthroughs_Complete_Guide.pdf](../Northwell_CPIDE_Lab_Walkthroughs_Complete_Guide.pdf)

---

## Verified Lab Packages & Next-Level 1080p-Stage Demo Videos

| # | Module | Official Classroom 38844 Focus | GCP Trainer Prep (`imran@cloudanum.com`) | Dry-Run Score | Illustrated PDF | Enhanced Demo Video (`1920x980` @ 30fps) |
|--:|---|---|---|---:|---|---|
| 01 | M1 / EL | [Loading data into BigQuery](https://www.skills.google/ilt/classrooms/38844/focuses/295229) | [Practice `400`](https://gcptrainerprep.qwiklabs.com/authoring/labs/400) · [Status](https://gcptrainerprep.qwiklabs.com/labs/400/status) | **40 / 40** | [PDF (16 pp)](lab01-loading-data-bigquery/lab01-walkthrough-student.pdf) | [lab01-walkthrough-enhanced.mp4](lab01-walkthrough-enhanced.mp4) (`3:51`) |
| 02 | M2 / CDC | [Datastream: PostgreSQL Replication to BigQuery](https://www.skills.google/ilt/classrooms/38844/focuses/295230) | [Practice `2341`](https://gcptrainerprep.qwiklabs.com/authoring/labs/2341) · [Status](https://gcptrainerprep.qwiklabs.com/labs/2341/status) | **100 / 100** | [PDF (20 pp)](lab02-datastream-postgresql-bigquery/lab02-walkthrough-student.pdf) | [lab02-walkthrough-enhanced.mp4](lab02-walkthrough-enhanced.mp4) (`3:52`) |
| 03 | M3 / Lakehouse | [Lakehouse: Qwik Start](https://www.skills.google/ilt/classrooms/38844/focuses/295231) | [Practice `2326`](https://gcptrainerprep.qwiklabs.com/authoring/labs/2326) · [Status](https://gcptrainerprep.qwiklabs.com/labs/2326/status) | **100 / 100** | [PDF (19 pp)](lab03-lakehouse-qwik-start/lab03-walkthrough-student.pdf) | [lab03-walkthrough-enhanced.mp4](lab03-walkthrough-enhanced.mp4) (`3:44`) |
| 04 | M4 / ELT | [Create and execute a SQL workflow in Dataform](https://www.skills.google/ilt/classrooms/38844/focuses/295232) | [Practice `2269`](https://gcptrainerprep.qwiklabs.com/authoring/labs/2269) · [Status](https://gcptrainerprep.qwiklabs.com/labs/2269/status) | **80 / 80** | [PDF (18 pp)](lab04-dataform-sql-workflow/lab04-walkthrough-student.pdf) | [lab04-walkthrough-enhanced.mp4](lab04-walkthrough-enhanced.mp4) (`3:48`) |
| 05 | M5 / ETL Spark | [Use Managed Spark to Load BigQuery](https://www.skills.google/ilt/classrooms/38844/focuses/295233) | [Practice `2332`](https://gcptrainerprep.qwiklabs.com/authoring/labs/2332) · [Status](https://gcptrainerprep.qwiklabs.com/labs/2332/status) | **100 / 100** | [PDF (29 pp)](lab05-managed-spark-bigquery/lab05-walkthrough-student.pdf) | [lab05-walkthrough-enhanced.mp4](lab05-walkthrough-enhanced.mp4) (`4:02`) |
| 06 | M5 / Stream | [Streaming Data Pipeline for a Real-Time Dashboard with Dataflow](https://www.skills.google/ilt/classrooms/38844/focuses/295234) | [Practice `356`](https://gcptrainerprep.qwiklabs.com/authoring/labs/356) · [Status](https://gcptrainerprep.qwiklabs.com/labs/356/status) | **Verified¹** | [PDF (16 pp)](lab06-streaming-dataflow-dashboard/lab06-walkthrough-student.pdf) | [lab06-walkthrough-enhanced.mp4](lab06-walkthrough-enhanced.mp4) (`4:39`) |
| 07 | M6 / Eventarc | [Use Cloud Run Functions to Load BigQuery](https://www.skills.google/ilt/classrooms/38844/focuses/295235) | [Practice `2334`](https://gcptrainerprep.qwiklabs.com/authoring/labs/2334) · [Status](https://gcptrainerprep.qwiklabs.com/labs/2334/status) | **60 / 100²** | [PDF (15 pp)](lab07-cloud-run-functions-bigquery/lab07-walkthrough-student.pdf) | [lab07-walkthrough-enhanced.mp4](lab07-walkthrough-enhanced.mp4) (`3:55`) |

¹ **Lab 06 (`356`)** exposes no numeric `Run Step` checkpoints; all 8 tasks, 930 streamed rows, `My Saved Query`, and both Looker Studio real-time charts were verified live.  
² **Lab 07 (`2334`)** works 100% end-to-end (`loadBigQueryFromAvro` Gen2 active on `nodejs26`, Eventarc `object.v1.finalized` trigger firing HTTP 200, `loadavro.campaigns` verified with 10 rows, Cloud Logging verified), while the legacy Qwiklabs Step 3 grader still checks v1 Cloud Functions (`Please deploy the function`) after Google's Nov 12, 2026 `--gen2` update.

---

## Top Pitfalls to Warn Students About Before Each Lab

- **Lab 01 (`400` — Loading Data into BigQuery):**
  - **Write preference trap:** Console defaults to `Write if empty` (`WRITE_EMPTY`); Task 3 GCS load fails with `Already Exists` unless switched to **`Append to table`** (`--noreplace` in CLI).
  - **GCS URI prefix trap:** Omit `gs://` in the Console URI box (`cloud-training/OCBL013/...`), or format stays locked on `Avro` and hides `Auto detect`.
  - **`#standardSQL` comment trap:** Never flatten `#standardSQL` onto the same line as `SELECT` (`#` comments out the whole query).
- **Lab 02 (`2341` — Datastream PostgreSQL -> BigQuery):**
  - **Region mismatch caps score at `90/100`:** Derive region from `default_zone` (e.g., `europe-west4-c` -> `europe-west4`) and add `/32` suffixes to the 5 regional Datastream IPs; creating profiles in `europe-west1` caps Step 2 at `40/50`.
  - **Slot transaction error:** Run `SELECT PG_CREATE_LOGICAL_REPLICATION_SLOT(...)` in its own **separate query** in Cloud SQL Studio (`cannot create logical replication slot in transaction that has performed writes`).
  - **Defaults drift:** Pick `Enterprise` -> `Sandbox`, `PostgreSQL 14`, `2 vCPU / 10 GB`, `IP allowlisting` (not `Private connectivity`), **`Staleness limit = 0 seconds`** (not `15 minutes`), and click `Start` if `Create & Start` leaves the stream `Not started`.
- **Lab 03 (`2326` — Lakehouse Qwik Start):**
  - **2026 `+ Add data` UI drift:** Find Cloud Resource connections under **`Agent Platform` -> `BigQuery Federation` -> `...Lakehouse and Spanner (Cloud Resource)`**.
  - **Conditional IAM guardrail:** Preserve the pre-existing `allow_only_curriculum_roles` condition when granting `Storage Object Viewer` to `bqcx-*`.
  - **Policy-tag `SELECT *` denial:** After attaching `biglake-policy` to `address`, `phone`, and `postal_code`, `SELECT *` is denied by design — use `SELECT * EXCEPT(address, postal_code, phone)`.
- **Lab 04 (`2269` — Dataform SQL Workflow):**
  - **End-User OAuth `403 Forbidden`:** Never choose `Execute with end user credentials`; always execute `All actions` with the **Default Dataform Service Account**.
  - **Missing `Service Account Token Creator`:** Grant `Service Account Token Creator` alongside the BigQuery roles in IAM or workflow execution fails immediately.
  - **Repository region:** Match repository region to your lab's `default_zone` (`us-east4-c` -> `us-east4`), and verify the green `Compiled` badge before executing.
- **Lab 05 (`2332` — Managed Spark to BigQuery):**
  - **Private Google Access + `-bqtemp` bucket:** Enable `Private Google Access` on the regional `default` subnet AND create `<PROJECT_ID>-bqtemp` before submitting Spark.
  - **`--` flag separator:** Keep all `gcloud dataproc batches submit pyspark` flags BEFORE `--` and `--template=GCSTOBIGQUERY` args AFTER `--`.
- **Lab 06 (`356` — Streaming Dataflow + Looker Studio):**
  - **`(Stream)` template & regional dataset:** Create `taxirides.realtime` partitioned on `timestamp` in the **lab region** (`us-east1`), pick **Cloud Storage Text to BigQuery (Stream)** with `Max workers = 2` & `e2-medium`, **Cancel** the streaming job in Task 6, and set Looker Studio timestamp granularity to **`Date Hour Minute`**.
- **Lab 07 (`2334` — Cloud Run Functions + Eventarc):**
  - **Eventarc `storage.buckets.get` 403 fix:** Grant `roles/storage.legacyBucketReader` to `service-$PROJECT_NUMBER@gcp-sa-eventarc.iam.gserviceaccount.com` on `gs://$PROJECT_ID` before deploying.
  - **Exact filename & grader note:** Upload exact `campaigns.avro` (table name comes from `fileName.replace('.avro','')`), ignore benign `Job undefined` log text once 10 rows appear in `loadavro.campaigns`, and expect `60/100` due to the Step 3 legacy v1 grader bug.
