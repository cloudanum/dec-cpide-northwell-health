## Overview

Managed Service for Apache Spark is a fully managed, serverless execution environment that makes it easier to run open-source Apache Spark data processing and analytics workloads on Google Cloud without provisioning clusters, managing infrastructure, or manually tuning resources.

Managed Spark provides an optimized runtime environment designed to migrate and scale existing Spark batch and interactive workloads on Google Cloud. When you submit a batch workload, Managed Spark dynamically provisions the required driver and executor nodes, executes your job, and automatically tears down the compute resources upon completion.

Imagine you are a data engineer on a marketing analytics team responsible for loading daily advertising campaign exports—stored as Apache Avro files in Cloud Storage—into BigQuery for campaign performance reporting, without provisioning or maintaining persistent Spark clusters.

In this lab, you configure your Google Cloud environment and submit a batch workload to Managed Spark. You use the open-source Managed Service for Apache Spark templates <https://docs.cloud.google.com/managed-spark/docs/guides/templates> in Cloud Shell to read an Apache Avro file from Cloud Storage and load the transformed records into a BigQuery table.


### Objectives

In this lab, you learn how to perform the following tasks:


- Configure VPC Private Google Access, Cloud Storage staging buckets, and a BigQuery dataset to support a Managed Spark batch workload.

- Stage source Avro data in Cloud Storage and prepare the open-source Managed Spark templates PySpark package in Cloud Shell.

- Package the template dependencies and submit a Managed Spark runtime 
```
2.3
```
batch job using the Cloud Storage to BigQuery (
```
GCSTOBIGQUERY
```
) template.

- Query the target BigQuery table to verify automatic schema inference and record ingestion.


## Setup and requirements


### Before you click the Start Lab button
Note: Read these instructions.


Labs are timed and you cannot pause them. The timer, which starts when you click Start Lab, shows how long Google Cloud resources will be made available to you.

This Google Skills hands-on lab lets you do the lab activities yourself in a real cloud environment, not in a simulation or demo environment. It does so by giving you new, temporary credentials that you use to sign in and access Google Cloud for the duration of the lab.


### What you need

To complete this lab, you need:


- Access to a standard internet browser (Chrome browser recommended).

- Time to complete the lab.

Note: If you already have your own personal Google Cloud account or project, do not use it for this lab.
Note: If you are using a Pixelbook, open an Incognito window to run this lab.


### How to start your lab and sign in to the Google Cloud console


- 

Click the Start Lab button. If you need to pay for the lab, a dialog opens for you to select your payment method.
On the right is the Lab setup and access panel with the following:


- The Open Google Cloud console button

- The temporary credentials (username and password) that you must use for this lab

- Other information, if needed, to step through this lab


Note that the lab timer is located near the top of the page, showing the remaining time.


- 

Click Open Google Cloud console (or right-click and select Open Link in Incognito Window if you are running the Chrome browser).

The lab spins up resources, and then opens another tab that shows the Sign in page.

Tip: Arrange the tabs in separate windows, side-by-side.

Note: If you see the Choose an account dialog, click Use Another Account.        


- 

If necessary, copy the Username below and paste it into the Sign in dialog.

{{{user_0.username | "Username"}}}


You can also find the Username in the Lab setup and access panel.


- 

Click Next.


- 

Copy the Password below and paste it into the Welcome dialog.

{{{user_0.password | "Password"}}}


You can also find the Password in the Lab setup and access panel.


- 

Click Next.

Important: You must use the credentials the lab provides you. Do not use your Google Cloud account credentials. 


Note: Using your own Google Cloud account for this lab may incur extra charges.


- 

Click through the subsequent pages:


- Accept the terms and conditions.

- Do not add recovery options or two-factor authentication (because this is a temporary account).

- Do not sign up for free trials.


After a few moments, the Google Cloud console opens in this tab.

Note: To access Google Cloud products and services, click the Navigation menu or type the service or product name in the Search field.
[img:https://cdn.qwiklabs.com/9Fk8NYFp3quE9mF%2FilWF6%2FlXY9OUBi3UWtb2Ne4uXNU%3D] 


### Activate Google Cloud Shell

Google Cloud Shell is a virtual machine that is loaded with development tools. It offers a persistent 5GB home directory and runs on the Google Cloud.

Google Cloud Shell provides command-line access to your Google Cloud resources.


- 

In Cloud console, on the top right toolbar, click the Open Cloud Shell button.

[img:https://cdn.qwiklabs.com/WGBFVIap4CrFWut%2BGdNFzNxeelWYHF1IqYSMFH6Ouq4%3D] 


- 

Click Continue.


It takes a few moments to provision and connect to the environment. When you are connected, you are already authenticated, and the project is set to your PROJECT_ID. For example:

[img:https://cdn.qwiklabs.com/hmMK0W41Txk%2B20bQyuDP9g60vCdBajIS%2B52iI2f4bYk%3D] 

gcloud is the command-line tool for Google Cloud. It comes pre-installed on Cloud Shell and supports tab-completion.


- You can list the active account name with this command:


gcloud auth list


Output:

Credentialed accounts:
- @.com (active)


Example output:

Credentialed accounts:
- google1623327_student@qwiklabs.net


- You can list the project ID with this command:


gcloud config list project


Output:

[core]
project = 


Example output:

[core]
project = qwiklabs-gcp-44776a13dea667a6

Note: 
Full documentation of gcloud is available in the

gcloud CLI overview guide
<https://cloud.google.com/sdk/gcloud>.


## Task 1. Complete environment configuration tasks

Before submitting a Managed Spark batch job, you must prepare the underlying network, Cloud Storage buckets, and BigQuery destination dataset. Each component fulfills a specific architectural requirement in the serverless Spark execution pipeline.


### Enable Private Google Access on the default subnet

By default, Managed Spark provisions Spark driver and executor VMs without external IP addresses to minimize attack surfaces. Enabling Private Google Access on the regional subnet allows those internal-only Spark nodes to reach Google Cloud APIs—specifically 
```
storage.googleapis.com
```
and 
```
bigquery.googleapis.com
```
—over Google's private network backbone.


- 

In Cloud Shell, run 
```
gcloud compute networks subnets update
```
with the 
```
--enable-private-ip-google-access
```
flag to enable Private Google Access on the 
```
default
```
subnet in your lab region. This allows internal-only Spark executors to reach Cloud Storage and BigQuery APIs without external IP addresses:

## Enable Private Google Access on the default regional subnet for serverless Spark executors
gcloud compute networks subnets update default \
--region={{{project_0.default_region |REGION}}} \
--enable-private-ip-google-access


The command completes silently once the subnet configuration is updated.


### Create the Cloud Storage staging and temporary buckets

Your Managed Spark workload requires two distinct Cloud Storage buckets:


- 
A primary staging bucket (gs://) to store your input Avro dataset and stage the PySpark job dependencies and driver scripts submitted to Managed Spark.

- 
A temporary BigQuery staging bucket (gs://-bqtemp) required by the Spark BigQuery connector. When Spark writes a DataFrame to BigQuery in batch mode, the connector does not stream rows one by one. Instead, it writes intermediate files to this temporary Cloud Storage bucket first and then triggers an atomic BigQuery load job for high-throughput ingestion.


- 

Run 
```
gcloud storage buckets create
```
to provision the primary regional Cloud Storage bucket named after your Project ID for storing input data and staging PySpark job dependencies:

## Create the primary regional Cloud Storage bucket for input data and Spark job dependencies
gcloud storage buckets create gs://{{{project_0.project_id |PROJECT_ID}}} \
--project={{{project_0.project_id |PROJECT_ID}}} \
--location={{{project_0.default_region |REGION}}}


The terminal confirms that the primary staging bucket is being created:

Creating gs://{{{project_0.project_id |PROJECT_ID}}}/...


- 

Run 
```
gcloud storage buckets create
```
a second time to provision the dedicated temporary bucket (
```
-bqtemp
```
) required by the Spark BigQuery connector's indirect write path:

## Create the temporary Cloud Storage bucket used by the Spark BigQuery connector
gcloud storage buckets create gs://{{{project_0.project_id |PROJECT_ID}}}-bqtemp \
--project={{{project_0.project_id |PROJECT_ID}}} \
--location={{{project_0.default_region |REGION}}}


The terminal confirms that the temporary bucket is being created:

Creating gs://{{{project_0.project_id |PROJECT_ID}}}-bqtemp/...


### Create the target BigQuery dataset

While the Spark BigQuery connector can automatically create the destination table (
```
campaigns
```
) based on the inferred Avro schema, the parent BigQuery dataset must exist before the batch job runs.


- 

Run 
```
bq mk -d
```
to create the destination BigQuery dataset named loadavro that will hold the ingested campaign table:

## Create the target BigQuery dataset for the Avro ingestion job
bq mk -d loadavro


The terminal confirms that the dataset has been created:

Dataset '{{{project_0.project_id |PROJECT_ID}}}:loadavro' successfully created.


When you enable Private Google Access and create regional Cloud Storage buckets in , Google Cloud configures private routing paths from your VPC subnet to regional storage and BigQuery endpoints. This ensures all data transfers between your Spark executors, Cloud Storage buckets, and BigQuery remain within Google's internal network.

Click Check my progress to verify the objective.

Complete environment configuration tasks


## Task 2. Download lab assets

In this task, you use Cloud Shell to download the sample 
```
campaigns.avro
```
dataset, stage it into your primary Cloud Storage bucket, and unpack Managed Spark templates.

Managed Spark templates (Managed Spark templates on GitHub <https://github.com/GoogleCloudPlatform/dataproc-templates>) is Google's open-source collection of pre-built, production-ready PySpark and Java code templates for common source-to-sink batch and streaming data movement patterns (such as Cloud Storage to BigQuery, Pub/Sub to BigQuery, and JDBC to Spanner). Instead of writing custom boilerplate Spark ingestion code from scratch, you parameterize a template at runtime.


- 

In Cloud Shell, run 
```
wget
```
to download the sample 
```
campaigns.avro
```
binary file containing marketing campaign records into your local working directory, and verify that 
```
campaigns.avro
```
is saved:

## Download the sample Apache Avro dataset into Cloud Shell
wget https://storage.googleapis.com/cloud-training/dataengineering/lab_assets/idegc/campaigns.avro


- 

Run 
```
gcloud storage cp
```
to upload 
```
campaigns.avro
```
to your primary staging Cloud Storage bucket so that Managed Spark executors can read it in parallel, and verify that the transfer completes (
```
Operation completed over 1 objects
```
):

## Upload the sample Avro file to your primary Cloud Storage bucket
gcloud storage cp campaigns.avro gs://{{{project_0.project_id |PROJECT_ID}}}


- 

Run 
```
wget
```
to download the 
```
dataproc-templates.zip
```
archive containing the open-source Managed Spark templates source code into Cloud Shell, and confirm that 
```
dataproc-templates.zip
```
is saved locally:

## Download the Managed Spark templates archive
wget https://storage.googleapis.com/cloud-training/dataengineering/lab_assets/idegc/dataproc-templates.zip


- 

Run 
```
unzip
```
to extract the 
```
dataproc-templates/
```
directory structure and template files from 
```
dataproc-templates.zip
```
. You will see the extracted Python and Java template files listed in the terminal:

## Extract the Managed Spark templates repository archive
unzip dataproc-templates.zip


- 

Run 
```
cd
```
to change into the 
```
dataproc-templates/python
```
directory, which contains the 
```
main.py
```
driver entrypoint, 
```
setup.py
```
packaging script, and the 
```
dataproc_templates
```
Python modules. Your Cloud Shell prompt updates to end in 
```
dataproc-templates/python
```
:

## Change into the Python templates directory containing main.py and setup.py
cd dataproc-templates/python


Inside this directory, 
```
setup.py
```
packages all template modules into a distributable 
```
.egg
```
archive so that when you submit the job from Cloud Shell, the main driver script (
```
main.py
```
) and all Python module dependencies are uploaded to your Cloud Storage staging bucket and distributed across every Spark executor node.

Click Check my progress to verify the objective.

Download lab assets


## Task 3. Configure and execute the Spark code

In this task, you package the Python template distribution in Cloud Shell and submit the 
```
GCSTOBIGQUERY
```
batch workload on Managed Spark runtime 
```
2.3
```
.


### Package the Managed Spark templates distribution


- 

In Cloud Shell (from inside the 
```
dataproc-templates/python
```
directory), run 
```
python3 setup.py bdist_egg
```
to package the 
```
dataproc_templates
```
Python modules into a single distributable 
```
.egg
```
archive at 
```
dist/dataproc_templates_distribution.egg
```
, and verify that the 
```
.egg
```
file is written to 
```
dist/
```
:

## Build the Python .egg distribution so template modules can be distributed to Spark executors
python3 setup.py bdist_egg --output=dist/dataproc_templates_distribution.egg


The command compiles the Python package and writes 
```
dist/dataproc_templates_distribution.egg
```
.


### Submit the Cloud Storage to BigQuery Spark batch workload

Next, you submit 
```
main.py
```
to Managed Spark on runtime 
```
2.3
```
. Review the batch submission flags before running the command:


Flag
Purpose


```
--version=2.3
```

Runs the batch workload on Managed Spark runtime 
```
2.3
```
(Apache Spark 
```
3.5.3
```
, Python 
```
3.11
```
, and Scala 
```
2.13
```
), which includes a Spark BigQuery connector while the 
```
--properties
```
flag selects the connector build that matches the template's data source name.


--region
Specifies the regional control plane ({{{project_0.default_region
REGION}}}) where Managed Spark provisions the batch resources on the default VPC subnetwork configured with Private Google Access in Task 1.


--project
Specifies your Google Cloud project ID ({{{project_0.project_id
PROJECT_ID}}}).


--deps-bucket
Defines the Cloud Storage URI (gs://{{{project_0.project_id
PROJECT_ID}}}) where main.py and the .egg distribution are staged.


```
--py-files
```

Attaches 
```
dist/dataproc_templates_distribution.egg
```
so all template modules are available on the driver and executor 
```
PYTHONPATH
```
.


```
--jars
```

Attaches 
```
file:///usr/lib/spark/connector/spark-avro.jar
```
, the Spark Avro connector pre-installed inside the Managed Spark runtime 
```
2.3
```
container image, enabling 
```
spark.read.format("avro")
```
without downloading external Maven packages.


```
--properties
```

Points Managed Spark (
```
dataproc.sparkBqConnector.uri
```
) at the Scala 
```
2.13
```
BigQuery connector build (
```
gs://spark-lib/bigquery/spark-bigquery-with-dependencies_2.13-0.42.3.jar
```
), which provides the 
```
com.google.cloud.spark.bigquery
```
(
```
DefaultSource
```
) data source class that the template code calls.


```
--labels
```

Tags the batch resource with 
```
job_type=dataproc_template
```
.


After the 
```
--
```
delimiter, each template argument controls how the 
```
GCSTOBIGQUERY
```
PySpark template processes the data:


- 

```
--template=GCSTOBIGQUERY
```
: Selects the Cloud Storage to BigQuery batch ingestion template.

- 

```
--gcs.bigquery.input.format=avro
```
: Instructs the Spark DataFrame reader (
```
spark.read.format("avro")
```
) to parse the input files using the Apache Avro data source.

- 

```
--gcs.bigquery.input.location
```
: Points the reader to the Cloud Storage bucket (gs://) containing campaigns.avro.

- 

```
--gcs.bigquery.input.inferschema=true
```
: Enables automatic schema inference from the embedded Avro file header.

- 

```
--gcs.bigquery.output.dataset=loadavro
```
and 
```
--gcs.bigquery.output.table=campaigns
```
: Define the target BigQuery dataset and table (
```
loadavro.campaigns
```
).

- 

```
--gcs.bigquery.output.mode=overwrite
```
: Configures the Spark write mode to overwrite any existing data in 
```
loadavro.campaigns
```
, ensuring idempotent batch re-runs.

- 

```
--gcs.bigquery.temp.bucket.name
```
: Specifies the temporary Cloud Storage bucket (-bqtemp) used by the bundled Spark BigQuery connector (temporaryGcsBucket) to stage intermediate data before loading into BigQuery.


- 

Run 
```
gcloud dataproc batches submit pyspark
```
in Cloud Shell to submit 
```
main.py
```
on Managed Spark runtime 
```
2.3
```
with the 
```
GCSTOBIGQUERY
```
template arguments. Watch the streamed Spark driver logs in Cloud Shell and wait for the 
```
Batch [...] finished.
```
confirmation message:

## Submit the GCSTOBIGQUERY PySpark template on Managed Spark runtime 2.3 to load campaigns.avro into BigQuery
gcloud dataproc batches submit pyspark main.py \
--version=2.3 \
--region={{{project_0.default_region |REGION}}} \
--project={{{project_0.project_id |PROJECT_ID}}} \
--deps-bucket=gs://{{{project_0.project_id |PROJECT_ID}}} \
--py-files=dist/dataproc_templates_distribution.egg \
--jars=file:///usr/lib/spark/connector/spark-avro.jar \
--properties=dataproc.sparkBqConnector.uri=gs://spark-lib/bigquery/spark-bigquery-with-dependencies_2.13-0.42.3.jar \
--labels=job_type=dataproc_template \
-- \
--template=GCSTOBIGQUERY \
--gcs.bigquery.input.format=avro \
--gcs.bigquery.input.location=gs://{{{project_0.project_id |PROJECT_ID}}} \
--gcs.bigquery.input.inferschema=true \
--gcs.bigquery.output.dataset=loadavro \
--gcs.bigquery.output.table=campaigns \
--gcs.bigquery.output.mode=overwrite \
--gcs.bigquery.temp.bucket.name={{{project_0.project_id |PROJECT_ID}}}-bqtemp


The batch submission streams driver output to Cloud Shell and takes approximately 2 to 4 minutes to complete. When finished, the terminal outputs 
```
Batch [...] finished.
```


Note: You may safely ignore any warning stating: WARN FileStreamSink: Assume no metadata directory. Error while looking for metadata directory in the path... Because this is a batch read over a static bucket path rather than a structured streaming checkpoint directory, a metadata directory is not required.
Note: If you see an error message stating that the batch job has failed while initial regional resources are warming up, wait a moment and re-run the command until the batch job succeeds.

When you submit the batch job, Managed Spark provisions an ephemeral serverless runtime 2.3 environment in  attached to the default subnet, loads the pre-installed spark-avro.jar connector alongside the Scala 2.13 Spark BigQuery connector specified by dataproc.sparkBqConnector.uri, reads campaigns.avro into a Spark DataFrame, stages intermediate records in gs://-bqtemp, and executes a BigQuery load job into loadavro.campaigns.

Click Check my progress to verify the objective.

Configure and execute the Spark code


## Task 4. Confirm that the data was loaded into BigQuery

After an 
```
overwrite
```
batch ingestion job finishes, it is essential to verify both the inferred table schema (column names and data types) and the loaded row count in BigQuery to confirm that the Avro header was parsed accurately and all records were committed.


- 

In Cloud Shell, run 
```
bq query
```
with 
```
--use_legacy_sql=false
```
to query all rows and columns from 
```
loadavro.campaigns
```
, and inspect the returned table to verify that all 10 campaign records and 7 Avro-inferred columns are present:

## Query the loadavro.campaigns table in BigQuery to verify the inferred schema and loaded rows
bq query \
--use_legacy_sql=false \
'SELECT * FROM `loadavro.campaigns`;'


- 

Verify that the query returns the 10 loaded campaign records with their inferred column names (
```
created_at
```
, 
```
period
```
, 
```
campaign_name
```
, 
```
amount
```
, 
```
advertising_channel
```
, 
```
bid_type
```
, and 
```
id
```
):

Example output:

+------------+--------+---------------------+--------+---------------------+----------+-----+
| created_at | period |    campaign_name    | amount | advertising_channel | bid_type | id  |
+------------+--------+---------------------+--------+---------------------+----------+-----+
| 2020-09-17 |     90 | NA - Video - Other  |     41 | Video               | CPC      |  81 |
| 2021-01-19 |     30 | NA - Video - Promo  |    325 | Video               | CPC      | 137 |
| 2021-06-28 |     30 | NA - Video - Promo  |     78 | Video               | CPC      | 214 |
| 2021-03-15 |     30 | EU - Search - Brand |    465 | Search              | CPC      | 170 |
| 2022-01-01 |     30 | EU - Search - Brand |     83 | Search              | CPC      | 276 |
| 2020-02-18 |     30 | EU - Search - Brand |     30 | Search              | CPC      |  25 |
| 2021-06-08 |     30 | EU - Search - Brand |    172 | Search              | CPC      | 201 |
| 2020-11-29 |     60 | EU - Search - Other |     83 | Search              | CPC      | 115 |
| 2021-09-11 |     30 | EU - Search - Other |     86 | Search              | CPC      | 237 |
| 2022-02-17 |     30 | EU - Search - Other |     64 | Search              | CPC      | 296 |
+------------+--------+---------------------+--------+---------------------+----------+-----+


When you run 
```
bq query --use_legacy_sql=false
```
, BigQuery executes a GoogleSQL query job (
```
jobservice.getqueryresults
```
) against the newly created 
```
loadavro.campaigns
```
table. Because the Avro file embedded both data types and field names in its self-describing header, the Spark BigQuery connector automatically mapped the Avro schema to BigQuery native column types without requiring a manual schema definition file.

Click Check my progress to verify the objective.

Confirm that the data is loaded into BigQuery


## Congratulations!

You configured a Google Cloud environment for serverless Spark execution, staged an Apache Avro dataset in Cloud Storage, and executed a Managed Spark batch workload using Managed Spark templates to automatically infer the schema and load the data into BigQuery.


#
