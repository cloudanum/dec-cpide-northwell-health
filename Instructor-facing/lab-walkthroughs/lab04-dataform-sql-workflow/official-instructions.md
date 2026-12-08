# Create and execute a SQL workflow in Dataform

Source: Google Cloud Training / GCP Trainer Prep, lab ID 2269 (`/authoring/labs/2269`). Extracted from the student lab view on December 6, 2026. The text below preserves the official instructions; current-run observations and UI differences are documented separately in `walkthrough-student.html`.

## Overview

This lab walks you through the process to create and execute a SQL workflow in Dataform to load data in BigQuery.

### Learning objectives

- Create a Dataform repository.
- Create and initialize a Dataform development workspace.
- Create and execute a SQL workflow.
- View execution logs in Dataform.

## Setup

For each lab, you get a new Google Cloud project and set of resources for a fixed time at no cost.

- Sign in to Google Skills using an incognito window.
- Note the lab's access time (for example, `1:15:00`), and make sure you can finish within that time.

There is no pause feature. You can restart if needed, but you have to start at the beginning.

- When ready, click Start lab.
- Note your lab credentials (Username and Password). You will use them to sign in to the Google Cloud Console.
- Click Open Google Console.
- Click Use another account and copy/paste credentials for this lab into the prompts.

If you use other credentials, you'll receive errors or incur charges.

- Accept the terms and skip the recovery resource page.

Note: Do not click End Lab unless you have finished the lab or want to restart it. This clears your work and removes the project.

## Task 1. Create a Dataform repository

- In the Console, expand the Navigation menu, then select BigQuery > Dataform.
- Click CREATE REPOSITORY.
- On the Create repository page, do the following:
  - In the Repository ID field, enter `quickstart-repository`.
  - In the Region list, select the lab's region. (The region value was blank in the extracted official text.)
  - Click CREATE.
- Once the repository is created, you will see the Dataform service account. Copy and save the service account. You will need to use it later to assign necessary permissions.
- Ignore the warning regarding the role needed to execure queries. You will grant the necessary permissions in a later step using the service account name you copied in the prior step.
- Click Go to Repositories.

Note: If you get permission denied error related to API request wait for few minutes and create the repository again.

### Test completed task

Click Check my progress to verify the objective: Create a Dataform repository.

## Task 2. Create and initialize a Dataform development workspace

- On the Dataform page, click on the quickstart-repository repository you just created.
- Click CREATE DEVELOPMENT WORKSPACE.
- In the Create development workspace window, do the following:
  - In the Workspace ID field, enter `quickstart-workspace`.
  - Click CREATE.
- Once created, click on the quickstart-workspace development workspace.
- Click INITIALIZE WORKSPACE.

### Test completed task

Click Check my progress to verify the objective: Create a Dataform workspace.

## Task 3. Create a SQLX file for defining a view

In this section, you define a view that you will later use as a data source for a table.

- In the Files pane, next to `definitions`, click the More menu (the 3 vertical dots that appear to the right of `definitions` when you hover over it).
- Click Create file.
- In the Create new file pane, do the following:
  - In the Add a file path field, enter `definitions/quickstart-source.sqlx`.
  - Click CREATE FILE.

### Define a view

- In the Files pane, expand the definitions folder.
- Click `quickstart-source.sqlx`.
- In the file, enter the following code snippet:

```sqlx
config {
  type: "view"
}

SELECT
  "apples" AS fruit,
  2 AS count
UNION ALL
SELECT
  "oranges" AS fruit,
  5 AS count
UNION ALL
SELECT
  "pears" AS fruit,
  1 AS count
UNION ALL
SELECT
  "bananas" AS fruit,
  0 AS count
```

## Task 4. Create a SQLX file for table definition

In the following sections, you define the table type in a SQLX file, and then write a `SELECT` statement to define the table structure within the same file.

- In the Files pane, next to `definitions`, click the More menu, and then select Create file.
- In the Add a file path field, enter `definitions/quickstart-table.sqlx`.
- Click CREATE FILE.

### Define the table type, structure and dependencies

- In the Files pane, expand the `definitions` directory.
- Select `quickstart-table.sqlx`, and then enter the following table type and `SELECT` statement:

```sqlx
config {
  type: "table"
}

SELECT
  fruit,
  SUM(count) as count
FROM ${ref("quickstart-source")}
GROUP BY 1
```

Note: You might notice an error note in the compiled queries section. Ignore the message and proceed to further steps to execute the workflow.

## Task 5. Grant Dataform access to BigQuery

- In the Google Cloud console, on the Navigation menu, select IAM & Admin > IAM.
- Click VIEW BY PRINCIPALS. Next, click GRANT ACCESS.
- In the New principals field, enter the Dataform service account ID you copied in Task 1.
- In the Select a role drop-down list, select the BigQuery Job User role.
- Click Add another role, and then in the Select a role drop-down list, select the BigQuery Data Editor role.
- Click Add another role, and then in the Select a role drop-down list, select the BigQuery Data Viewer role.
- Click Save.

Note: Newly created lab projects and user credentials can take several minutes to propagate across Google Cloud IAM. If you encounter a `403` or `IAM policy update failed` error when clicking Save, wait several minutes and try saving again.

### Test completed task

Click Check my progress to verify the objective. The new roles can take a couple of minutes to process, so if the check fails, wait a few minutes and try again: Grant Dataform access to BigQuery.

## Task 6. Execute the workflow

- In the Console, go to Navigation Menu > BigQuery > Dataform.
- Click on quickstart-repository to open the repository.
- Click on quickstart-workspace to open the development workspace.
- On the quickstart-workspace page, click START EXECUTION.
- In the Authentication section, select `Execute with user credentials of student-xx-xxxxxxxxxxxx@qwiklabs.net`.
- Click the drop down labeled Select actions to execute.
- Pick Select all from the drop down list. Now click OK.
- Leave all other items as the default values.
- Click START EXECUTION at the bottom of the page.
- Accept the sign in as your student account. On the next page of the sign in scroll to the bottom and click Allow.

Dataform uses the default repository settings to create the contents of your workflow in a BigQuery dataset called `dataform`.

### Test completed task

Click Check my progress to verify the objective: Create and execute the SQL workflow.

### View execution logs

- On the quickstart-workspace page, click EXECUTIONS to open the Executions pane.
- To view details of your execution, click the latest execution.

## End your lab

When you have completed your lab, click End Lab. Google Skills removes the resources you’ve used and cleans the account for you.

You will be given an opportunity to rate the lab experience. Select the applicable number of stars, type a comment, and then click Submit.

The number of stars indicates the following:

- 1 star = Very dissatisfied
- 2 stars = Dissatisfied
- 3 stars = Neutral
- 4 stars = Satisfied
- 5 stars = Very satisfied

You can close the dialog box if you don't want to provide feedback.

For feedback, suggestions, or corrections, please use the Support tab.

Copyright 2026 Google LLC All rights reserved. Google and the Google logo are trademarks of Google LLC. All other company and product names may be trademarks of the respective companies with which they are associated.
