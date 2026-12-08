# Official Google Cloud YouTube Videos (< 6 Minutes) — CPIDE Course Companion

**Course:** Introduction to Data Engineering on Google Cloud (`CPIDE` / `T-IDEGC-B`, v1.0)  
**Cohort:** Northwell Health (Classroom `38844` · December 8, 2026)  
**Selection Criteria:** 100% official **Google Cloud Tech** (`@GoogleCloudTech`) channel videos, verified live, each **strictly under 6 minutes** (`2:27`–`5:40`, ~21 minutes total), mapped directly to the official CPIDE modules and hands-on labs.

---

## Quick Section-by-Section Summary

| # | Course Section (Official Module) | Paired Lab(s) | Official Video Title & Link | Channel | Duration |
|--:|---|---|---|---|--:|
| **1** | **Module 1:** *Data engineering tasks and components* *(+ Module 4 ELT foundation)* | **Lab 01:** *Loading Data into BigQuery*<br>**Lab 04:** *SQL Workflow in Dataform* | [What is BigQuery?](https://www.youtube.com/watch?v=m8WqxLd1jSc) | Google Cloud Tech | `2:27` |
| **2** | **Module 2:** *Data replication and migration* | **Lab 02:** *Datastream: PostgreSQL Replication to BigQuery* | [Introduction to Datastream for BigQuery](https://www.youtube.com/watch?v=vMo6Zgkvt40) | Google Cloud Tech | `5:40` |
| **3** | **Module 3:** *The extract and load (EL) data pipeline pattern* | **Lab 03:** *Lakehouse: Qwik Start* *(+ Lab 05 Managed Spark)* | [Designing your Apache Iceberg lakehouse on Google Cloud](https://www.youtube.com/watch?v=f_lDkeNOxIQ) | Google Cloud Tech | `3:16` |
| **4** | **Module 5:** *The extract, transform, and load (ETL) data pipeline pattern* | **Lab 06:** *Streaming Data Pipeline for a Real-Time Dashboard with Dataflow* | [Dataflow for Real-time ETL and Integration](https://www.youtube.com/watch?v=S_eDmQYMRg8) | Google Cloud Tech | `5:29` |
| **5** | **Module 6:** *Automation techniques* | **Lab 07:** *Use Cloud Run Functions to Load BigQuery* | [Understanding event driven architecture](https://www.youtube.com/watch?v=KnoTjDjIsAI) | Google Cloud Tech | `4:17` |

---

## Detailed Instructor & Student Notes by Section

### 1. [What is BigQuery?](https://www.youtube.com/watch?v=m8WqxLd1jSc) (`2:27`)
- **Official Channel:** Google Cloud Tech (*Google Cloud Drawing Board*)
- **Relevant Course Section:**
  - **Primary:** **Module 1 — *Data engineering tasks and components*** (play right before the *Query terabytes of data in seconds* demo and **Lab 01: *Loading Data into BigQuery***).
  - **Secondary tie-in:** **Module 4 — *The extract, load, and transform (ELT) data pipeline pattern*** (explains why BigQuery's decoupled storage and serverless SQL compute allow raw data to land first and transform in-warehouse via SQL / Dataform).
- **Key Takeaways for Students:**
  - Visualizes how BigQuery separates petabyte-scale storage (Colossus) from serverless distributed SQL execution (Dremel), eliminating cluster sizing before running `bq load` or `CREATE TABLE AS SELECT` in Lab 01.

---

### 2. [Introduction to Datastream for BigQuery](https://www.youtube.com/watch?v=vMo6Zgkvt40) (`5:40`)
- **Official Channel:** Google Cloud Tech
- **Relevant Course Section:** **Module 2 — *Data replication and migration*** (play when introducing Change Data Capture and before **Lab 02: *Datastream: PostgreSQL Replication to BigQuery***).
- **Key Takeaways for Students:**
  - Demonstrates serverless log-based CDC from operational OLTP databases (PostgreSQL / MySQL / Oracle / Cloud SQL) directly into BigQuery without managing Kafka or custom connectors.
  - Shows the exact building blocks students configure in Lab 02: source & destination **Connection Profiles**, historical backfill + continuous streaming **Streams**, and BigQuery's self-merging tables (`max_staleness`).

---

### 3. [Designing your Apache Iceberg lakehouse on Google Cloud](https://www.youtube.com/watch?v=f_lDkeNOxIQ) (`3:16`)
- **Official Channel:** Google Cloud Tech *(Published December 2026)*
- **Relevant Course Section:** **Module 3 — *The extract and load (EL) data pipeline pattern*** (play during the Lakehouse / BigLake architecture discussion before **Lab 03: *Lakehouse: Qwik Start***; also previews **Module 5**'s *Managed Service for Apache Spark*).
- **Key Takeaways for Students:**
  - Breaks down the 4 architectural pillars of a Google Cloud Lakehouse: Cloud Storage object layout, unified Lakehouse catalog, multi-engine compute across **BigQuery** and **Managed Service for Apache Spark**, and fine-grained IAM / column-level governance—directly mirroring the delegated Cloud Resource connection and Policy Tags used in Lab 03.

---

### 4. [Dataflow for Real-time ETL and Integration](https://www.youtube.com/watch?v=S_eDmQYMRg8) (`5:29`)
- **Official Channel:** Google Cloud Tech
- **Relevant Course Section:** **Module 5 — *The extract, transform, and load (ETL) data pipeline pattern*** (play when contrasting streaming/code-heavy ETL against SQL ELT, right before **Lab 06: *Creating a Streaming Data Pipeline for a Real-Time Dashboard with Dataflow***).
- **Key Takeaways for Students:**
  - Shows why continuous streams and custom transformation logic belong *upstream* of BigQuery in a serverless Apache Beam / Dataflow pipeline.
  - Highlights Dataflow pre-built & flex templates, automatic horizontal worker scaling, and low-latency streaming writes into BigQuery for live Looker Studio dashboards.

---

### 5. [Understanding event driven architecture](https://www.youtube.com/watch?v=KnoTjDjIsAI) (`4:17`)
- **Official Channel:** Google Cloud Tech
- **Relevant Course Section:** **Module 6 — *Automation techniques*** (play when introducing event-driven pipeline triggers vs. scheduled DAGs, right before **Lab 07: *Use Cloud Run Functions to Load BigQuery***).
- **Key Takeaways for Students:**
  - Connects the exact event-driven Google Cloud services covered in Module 6—**Eventarc**, **Pub/Sub**, **Cloud Run / Cloud Run Functions**, **Dataflow**, and **Dataproc**—showing how a Cloud Storage `finalized` file-drop event decouples data producers from automated downstream BigQuery ingestion.
