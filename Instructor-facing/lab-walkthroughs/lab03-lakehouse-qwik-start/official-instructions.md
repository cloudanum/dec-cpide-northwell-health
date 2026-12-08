# Lakehouse: Qwik Start — Official Instructions

Trainer Prep lab ID: 2326 (GSP1040). Extracted from the live authoring view on December 6, 2026. Dynamic project, bucket, and taxonomy names remain as placeholders where the source page did not expose them as text.

## Overview

Lakehouse <https://cloud.google.com/products/lakehouse> is a unified storage engine that simplifies data access for data warehouses and lakes by providing uniform fine-grained access control across multi-cloud storage and open formats.

Lakehouse extends BigQuery's fine-grained row- and column-level security to tables on data resident object stores such as Amazon S3, Azure Data Lake Storage Gen2, and Google Cloud Storage. Lakehouse decouples access to the table from the underlying cloud storage data through access delegation. This feature helps you to securely grant row- and column-level access to users and pipelines in your organization without providing them full access to the table.

After you create a Lakehouse table, you can query it like other BigQuery tables. BigQuery enforces row- and column-level access controls, and every user sees only the slice of data that they are authorized to see. BigQuery APIs enforce governance policies on all access to the data. For example, the BigQuery Storage API <https://cloud.google.com/bigquery/docs/reference/storage> lets users access authorized data using open source query engines such as Apache Spark, as the following diagram shows:

 [img:https://cdn.qwiklabs.com/%2FQE2SCK7phKDnIV75oadCSC2snVF2rqu%2BlnLqKTyOLI%3D] 

## What you'll learn

In this lab, you learn how to perform the following tasks:

- Create and configure a Cloud Storage connection resource and IAM access.

- Create and query a Lakehouse table in BigQuery.

- Set up column-level access control policies using policy tags.

- Upgrade an existing external table to a Lakehouse table.

## Setup and requirements

### Before you click the Start Lab button

Read these instructions. Labs are timed and you cannot pause them. The timer, which starts when you click Start Lab, shows how long Google Cloud resources are made available to you.

This hands-on lab lets you do the lab activities in a real cloud environment, not in a simulation or demo environment. It does so by giving you new, temporary credentials you use to sign in and access Google Cloud for the duration of the lab.

To complete this lab, you need:

- Access to a standard internet browser (Chrome browser recommended).

Note: Use an Incognito (recommended) or private browser window to run this lab. This prevents conflicts between your personal account and the student account, which may cause extra charges incurred to your personal account.

- Time to complete the lab—remember, once you start, you cannot pause a lab.

Note: Use only the student account for this lab. If you use a different Google Cloud account, you may incur charges to that account.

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

### Activate Cloud Shell

Cloud Shell is a virtual machine that is loaded with development tools. It offers a persistent 5GB home directory and runs on the Google Cloud. Cloud Shell provides command-line access to your Google Cloud resources.

- 

Click Activate Cloud Shell  [img:https://cdn.qwiklabs.com/ep8HmqYGdD%2FkUncAAYpV47OYoHwC8%2Bg0WK%2F8sidHquE%3D]  at the top of the Google Cloud console.

- 

Click through the following windows:

- Continue through the Cloud Shell information window.

- Authorize Cloud Shell to use your credentials to make Google Cloud API calls.

When you are connected, you are already authenticated, and the project is set to your Project_ID, . The output contains a line that declares the Project_ID for this session:

Your Cloud Platform project in this session is set to {{{project_0.project_id | "PROJECT_ID"}}}

```
gcloud
```
 is the command-line tool for Google Cloud. It comes pre-installed on Cloud Shell and supports tab-completion.

- (Optional) You can list the active account name with this command:

gcloud auth list

- Click Authorize.

Output:

ACTIVE: *
ACCOUNT: {{{user_0.username | "ACCOUNT"}}}

To set the active account, run:
    $ gcloud config set account `ACCOUNT`

- (Optional) You can list the project ID with this command:

gcloud config list project

Output:

[core]
project = {{{project_0.project_id | "PROJECT_ID"}}}

Note: For full documentation of 
```
gcloud
```
, in Google Cloud, refer to the gcloud CLI overview guide <https://cloud.google.com/sdk/gcloud>.

## Task 1. Create a connection resource

Lakehouse tables access Google Cloud Storage data using a connection resource <https://cloud.google.com/bigquery/docs/working-with-connections>. You can associate a connection resource with a single table or an arbitrary group of tables in the project.

- 

In the Google Cloud console, on the Navigation menu, select BigQuery > Studio. If prompted, click Done.

- 

To create a connection, in the Data Explorer pane, click + Add data.

- 

In the search bar for data sources, search for Agent Platform, and then click the Agent Platform result.

- 

Under Access external data in place, select BigQuery Federation.

- 

In the Connection type list, select Agent Platform remote models, remote functions, Lakehouse and Spanner (Cloud Resource).

- 

For Connection ID, type my-connection.

- 

For Location type, select Multi-region, and then select US (multiple regions in United States) from the dropdown.

- 

Click Create connection.

- 

To view your connection information, in the Data Explorer pane, expand External connections, and then select us.my-connection.

 [img:https://cdn.qwiklabs.com/wtaulJXa7%2FllXo4MGc0b1RGdE%2Fqf3OXAZRH%2FK%2BOVzoE%3D] 

- In the Connection info section, copy the Service account ID value. You need this ID in the next task.

Click Check my progress to verify the objective.

Create the connection resource

## Task 2. Set up access to a Cloud Storage data lake

In this task, you give the new connection resource read-only access to the Cloud Storage data lake so that BigQuery can access Cloud Storage files on behalf of users. Granting the connection resource service account the Storage Object Viewer <https://cloud.google.com/storage/docs/access-control/iam-roles> IAM role lets the service account access Cloud Storage buckets.

- 

On the Navigation menu, select IAM & Admin > IAM.

- 

Click Grant access.

- 

In the New principals field, enter the service account ID that you copied earlier.

- 

In the Select a role field, select Cloud Storage, and then select Storage Object Viewer.

 [img:https://cdn.qwiklabs.com/4nLlep2svw4dA7P7qBWUqn7uUvAVXkbuvQOxSQsTzVc%3D] 

- Click Save.

Note: Newly created lab projects and user credentials can take several minutes to propagate across Google Cloud IAM. If you encounter a 
```
403
```
 or 
```
IAM policy update failed
```
 error when clicking Save, wait several minutes and try saving again.

Note: After you migrate users to Lakehouse tables, remove direct Cloud Storage permissions from existing users. Direct file access allows users to bypass governance policies (such as row- and column-level security) set on Lakehouse tables.

Click Check my progress to verify the objective.

Set up access to a Cloud Storage data lake

## Task 3. Create a Lakehouse table

The following example uses the CSV file format, but you can use any format supported by Lakehouse, as shown in Lakehouse limitations <https://cloud.google.com/bigquery/docs/biglake-intro#limitations>. If you are familiar with creating tables in BigQuery, then this process is similar. The only difference is that you specify the associated cloud resource connection.

Note: For optimal performance, use Cloud Storage single-region or dual-region buckets rather than multi-region buckets.

If you do not provide a schema and did not grant the service account access to the bucket in the previous task, this step fails with an access denied message.

### Create a dataset

- 

Return to BigQuery > Studio.

- 

In the Data Explorer pane, click View actions (⋮) next to your project ID, and then select Create dataset.

 [img:https://cdn.qwiklabs.com/JaVpqJtJJF%2BwhBvT9%2BEy48OZ0d31snmw4yPUjTMANsM%3D] 

- 

For Dataset ID, type demo_dataset.

- 

For Location type, select Multi-region, and then select US (multiple regions in United States) from the dropdown.

- 

Leave the remaining settings as their defaults, and click Create dataset.

Now that you have created a dataset, you can import an existing dataset from Cloud Storage into BigQuery.

### Create the table

- Click View actions (⋮) next to demo_dataset, and then select Create table.

 [img:https://cdn.qwiklabs.com/oDuyuYXx7zybjnHPow1BUGi%2F70raPJrsJZWsYqLLkwE%3D] 

- For Create table from, select Google Cloud Storage from the dropdown.

Note: Your lab environment includes a preconfigured Cloud Storage bucket with two datasets that you use in this lab.

- 

Click Browse to select the dataset. Navigate to the bucket named , select the customer.csv file to import it into BigQuery, and then click Select.

- 

Under Destination, verify that Project is set to your lab project and Dataset is set to demo_dataset.

- 

For Table, type biglake_table.

- 

For Table type, select External table.

- 

Select the Create a Lakehouse table using a Cloud Resource connection checkbox.

Verify that your connection ID us.my-connection is selected. Your configuration should resemble the following:

 [img:https://cdn.qwiklabs.com/axqq1UP9Hu4%2BSa2%2FzzL7lRgwvTUidbNsOzSN0OOk2Y4%3D] 

- Under Schema, enable Edit as text, and then copy and paste the following schema into the text box:

[
  {
    "name": "customer_id",
    "type": "INTEGER",
    "mode": "REQUIRED"
  },
  {
    "name": "first_name",
    "type": "STRING",
    "mode": "REQUIRED"
  },
  {
    "name": "last_name",
    "type": "STRING",
    "mode": "REQUIRED"
  },
  {
    "name": "company",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "address",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "city",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "state",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "country",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "postal_code",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "phone",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "fax",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "email",
    "type": "STRING",
    "mode": "REQUIRED"
  },
  {
    "name": "support_rep_id",
    "type": "INTEGER",
    "mode": "NULLABLE"
  }
]

Note: Typically, data lakes do not have a predefined schema. In this lab, you use a predefined schema to make setting column-level policies clearer.

- Click Create Table.

Click Check my progress to verify the objective.

Create the Lakehouse table

## Task 4. Query a Lakehouse table through BigQuery

Now that you have created the Lakehouse table, you can use any BigQuery client to submit a query.

- 

In the Data Explorer pane, expand demo_dataset, and then click biglake_table.

- 

On the biglake_table preview toolbar, click Query.

- 

In the query editor, enter the following query to query the Lakehouse table:

SELECT * FROM `{{{project_0.project_id|Project ID}}}.demo_dataset.biglake_table`

- 

Click Run.

- 

Verify that all of the columns and data appear in the resulting table.

## Task 5. Set up access control policies

After you create a Lakehouse table, you can manage it in the same way as a BigQuery table. To create access control policies for Lakehouse tables, you first create a taxonomy of policy tags following the BigQuery policy tag best practices <https://cloud.google.com/bigquery/docs/best-practices-policy-tags>, and then apply the policy tags to sensitive rows or columns. In this task, you create a column-level policy. For instructions on setting up row-level security, see the BigQuery row-level security guide <https://cloud.google.com/bigquery/docs/managing-row-level-security>.

For this lab, your environment includes a preconfigured BigQuery taxonomy named  and an associated policy tag named biglake-policy.

### Add policy tags to columns

Now, you use the policy tag to restrict access to specific columns within the BigQuery table. For this example, you restrict access to sensitive information such as address, postal code, and phone number.

- 

On the Navigation menu, select BigQuery > Studio.

- 

In the Data Explorer pane, navigate to demo_dataset > biglake_table, and then click the table to open the table schema page.

- 

Click the Edit dropdown, and then select Edit schema.

- 

Select the checkboxes next to the address, postal_code, and phone fields.

- 

Click Add policy tag.

- 

Click  to expand it, and then select biglake-policy.

 [img:https://cdn.qwiklabs.com/0W9UaTrGb5IR2ayx4OaWkC2baBZC8TgQZiyxn66vNHY%3D] 

- 

Click Select.

Your columns now have the policy tags attached to them.

 [img:https://cdn.qwiklabs.com/qwQA8ShY6kZZzTIQwdwDELFFOPLJMaX7uL9wK1bYaUc%3D] 

- 

Click Save.

- 

Verify that your table schema resembles the following:

 [img:https://cdn.qwiklabs.com/M%2F74ylN32%2BKXziYCijm5iCbLgvg7vNC3MuQKyw9M3eA%3D] 

Note: The warning icons on the columns indicate that you do not have access to those fields based on the security policies in place.

### Verify the column-level security

- 

Open the query editor for biglake_table.

- 

Enter the following query in the BigQuery query editor:

SELECT * FROM `{{{project_0.project_id|Project ID}}}.demo_dataset.biglake_table`

- 

Click Run.

You receive an Access Denied error:

 [img:https://cdn.qwiklabs.com/Gz3DfzE9CFOxq7JGwVc0aIoTBwririQRvMRZCnAoRtM%3D] 

- Run the following query, which omits the columns that you do not have access to:

SELECT *  EXCEPT(address, phone, postal_code)
FROM `{{{project_0.project_id|Project ID}}}.demo_dataset.biglake_table`

The query runs without any issues and returns the columns that you have access to. This example shows that you can also apply BigQuery column-level security to Lakehouse tables.

## Task 6. Upgrade external tables to Lakehouse tables

You can upgrade existing tables to Lakehouse tables by associating the existing table with a cloud resource connection. For a complete list of flags and arguments, see the 
```
bq update
```
 <https://cloud.google.com/bigquery/docs/reference/bq-cli-reference#bq_update> and 
```
bq mkdef
```
 <https://cloud.google.com/bigquery/docs/reference/bq-cli-reference#bq_mkdef> documentation.

### Create the external table

- 

In the Data Explorer pane, click View actions (⋮) next to demo_dataset, and then select Create table.

- 

For Create table from, select Google Cloud Storage from the dropdown.

- 

Click Browse to select the dataset. Navigate to the bucket named , select the invoice.csv file to import it into BigQuery, and then click Select.

- 

Under Destination, verify that Project is set to your lab project and Dataset is set to demo_dataset.

- 

For Table, type external_table.

- 

For Table type, select External table.

Note: Do not specify a Cloud Resource connection yet.

- Under Schema, enable Edit as text, and then copy and paste the following schema into the text box:

[
  {
    "name": "invoice_id",
    "type": "INTEGER",
    "mode": "REQUIRED"
  },
  {
    "name": "customer_id",
    "type": "INTEGER",
    "mode": "REQUIRED"
  },
  {
    "name": "invoice_date",
    "type": "TIMESTAMP",
    "mode": "REQUIRED"
  },
  {
    "name": "billing_address",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "billing_city",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "billing_state",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "billing_country",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "billing_postal_code",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "total",
    "type": "NUMERIC",
    "mode": "REQUIRED"
  }
]

- Click Create Table.

Click Check my progress to verify the objective.

Create the external table

### Update the external table to a Lakehouse table

- Open a new Cloud Shell window and run the following command to generate a new external table definition <https://cloud.google.com/bigquery/external-table-definition#table-definition> that specifies the connection to use:

export PROJECT_ID=$(gcloud config get-value project)
bq mkdef \
--autodetect \
--connection_id=$PROJECT_ID.US.my-connection \
--source_format=CSV \
"gs://$PROJECT_ID/invoice.csv" > /tmp/tabledef.json

- Verify that the command created your table definition:

cat /tmp/tabledef.json

- Retrieve the schema from your table:

bq show --schema --format=prettyjson  demo_dataset.external_table > /tmp/schema

- Update the table using the new external table definition:

bq update --external_table_definition=/tmp/tabledef.json --schema=/tmp/schema demo_dataset.external_table

Click Check my progress to verify the objective.

Update external table to Lakehouse table

### Verify the updated table

- 

On the Navigation menu, select BigQuery > Studio.

- 

In the Data Explorer pane, navigate to demo_dataset, and then click external_table.

- 

Open the Details tab.

- 

Under External Data Configuration, verify that the table now uses the Connection ID value 
```
us.my-connection
```
.

 [img:https://cdn.qwiklabs.com/raJ%2Fv27i2AJtoUEaenmD81RshuzTZG31CC5NA77c1t8%3D] 

Great! You successfully upgraded the existing external table to a Lakehouse table by associating it with a cloud resource connection.

## Congratulations!

In this lab, you created a connection resource, set up access to a Cloud Storage data lake, and created a Lakehouse table from it. You then queried the Lakehouse table through BigQuery and set up column-level access control policies. Lastly, you updated an existing external table to a Lakehouse table using the connection resource.

### Next steps / Learn more

Review the following documentation for more practice with Lakehouse:

- Introduction to Lakehouse external tables <https://cloud.google.com/bigquery/docs/biglake-intro>

- Query Cloud Storage data in Lakehouse tables <https://cloud.google.com/bigquery/docs/biglake-quickstart#query_a_biglake_table_using_connectors>

### Google Cloud training and certification

...helps you make the most of Google Cloud technologies. Our classes <https://cloud.google.com/training> include technical skills and best practices to help you get up to speed quickly and continue your learning journey. We offer fundamental to advanced level training, with on-demand, live, and virtual options to suit your busy schedule. Certifications <https://cloud.google.com/certification/> help you validate and prove your skill and expertise in Google Cloud technologies.

Manual Last Updated November 12, 2026

Lab Last Tested November 10, 2026

Copyright 2026 Google LLC. All rights reserved. Google and the Google logo are trademarks of Google LLC. All other company and product names may be trademarks of the respective companies with which they are associated.
