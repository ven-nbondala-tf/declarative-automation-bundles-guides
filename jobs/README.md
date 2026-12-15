# Jobs: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

This is the complete guide to Lakeflow Jobs in a bundle (formerly Databricks Asset Bundles). It starts with one realistic job you can deploy as it is, then covers every option worth knowing, each with YAML, when to use it and whether it was tested. Every field the `jobs` resource accepts is listed in [REFERENCE.md](REFERENCE.md).

## 1. What it deploys
The main bundle in this folder creates one job with two tasks: a Python script writes an `orders` table into a schema you already have, and a notebook reads it back and checks the row count. Both run on serverless compute. `bundle destroy` removes the job. It does not drop the `orders` table, so drop it yourself when you are done: `DROP TABLE <catalog>.<schema>.orders`.

The small bundle in [examples/](examples/README.md) holds one job per option below, so each option can be deployed and run on its own.

## 2. Prerequisites
- Databricks CLI 1.31.0, signed in with `databricks auth login` ([auth](../auth/README.md)).
- An existing Unity Catalog schema, with `USE CATALOG` on its catalog and `USE SCHEMA`, `CREATE TABLE`, `SELECT` and `MODIFY` on the schema. The bundle takes `catalog` and `schema` variables with no defaults, so a deploy fails with a clear error if you forget them, and it never needs the right to create schemas. Create the schema once, outside the bundle, for example `CREATE SCHEMA <catalog>.<schema>`.
- Permission to create jobs.
- A clean shell: no `DATABRICKS_TOKEN`, `DATABRICKS_HOST` or `BUNDLE_VAR_*` left over ([why](../core/variables-and-targets.md#two-traps-in-your-shell)).

## 3. Folder layout
```
jobs/
├── databricks.yml            bundle name, variables, include, sync, targets
├── resources/daily_sales.yml the job
├── src/write_orders.py       Python script task
├── src/read_orders.py        notebook task
├── examples/                 one small job per option, its own bundle
├── REFERENCE.md              every field, generated
└── tested-fields.txt         fields we tested, read by the generator
```

## 4. databricks.yml explained line by line

```yaml
# Jobs: a daily sales job that writes a table, then reads it, in a schema that already exists.
bundle:
  name: dab-jobs

variables:
  suffix:
    description: Short unique text added to names so repeated runs do not collide.
    default: demo
  catalog:
    description: Unity Catalog catalog of an existing schema. No default, so a deploy fails if it is missing.
  schema:
    description: Existing Unity Catalog schema the job writes to. No default, so a deploy fails if it is missing.

include:
  - resources/*.yml

# Keep documentation and examples out of the workspace upload.
sync:
  exclude:
    - README.md
    - REFERENCE.md
    - tested-fields.txt
    - examples/**

targets:
  dev:
    mode: development
    default: true
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${var.suffix}
```

- `bundle.name`: identifies the bundle in the workspace. The deployed state lives under this name.
- `variables.suffix`: a short unique text added to every name, so two people or two runs never collide. Set it with `BUNDLE_VAR_suffix=<text>`.
- `variables.catalog` and `variables.schema`: where the table goes. They have no default on purpose: a deploy without them stops at validate instead of writing to a catalog you did not choose. Set them with `BUNDLE_VAR_catalog=<catalog>` and `BUNDLE_VAR_schema=<schema>`.
- `include: resources/*.yml`: keeps one file per resource group, so `databricks.yml` stays short.
- `sync.exclude`: without it `bundle deploy` uploads this README and the reference to the workspace (we saw the file count drop from 4 to 2 in the pipelines project after adding it). Nothing in them is needed to run the job.
- `targets.dev.mode: development`: prefixes names with `[dev <short name>]`, pauses schedules and triggers, and prefixes the schema name (`dev_<short name>_...`) ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).
- `targets.dev.default: true`: the target used when you omit `-t`.
- `targets.dev.workspace.root_path` with `${var.suffix}`: gives every run its own folder and state, so a leftover from an earlier run is never reused. The docs show only bundle, target and user-name substitutions in `root_path`; `${var.suffix}` also resolved on CLI 1.31.0.

The job file:

```yaml
resources:
  jobs:
    daily_sales:
      name: dab-jobs-daily-sales-${var.suffix}
      description: Writes an orders table, then reads it back and checks the row count.
      max_concurrent_runs: 1
      tags:
        project: dab-guides
      parameters:
        - name: catalog
          default: ${var.catalog}
        - name: schema
          default: ${var.schema}
      environments:
        - environment_key: serverless
          spec:
            environment_version: "4"
      tasks:
        - task_key: write_orders
          environment_key: serverless
          spark_python_task:
            python_file: ../src/write_orders.py
            parameters:
              - "{{job.parameters.catalog}}"
              - "{{job.parameters.schema}}"
        - task_key: read_orders
          depends_on:
            - task_key: write_orders
          environment_key: serverless
          notebook_task:
            notebook_path: ../src/read_orders.py
            base_parameters:
              catalog: "{{job.parameters.catalog}}"
              schema: "{{job.parameters.schema}}"
```

- `parameters`: job-level parameters with defaults. The defaults come from the `catalog` and `schema` variables.
- `environments` and `environment_key`: serverless compute needs an environment for Python script tasks. `environment_version: "4"` worked on CLI 1.31.0.
- `depends_on`: runs `read_orders` only after `write_orders` succeeds.
- `spark_python_task.parameters`: arguments the script reads from `sys.argv`.
- `notebook_task.base_parameters`: values for the notebook's widgets.
- Paths such as `../src/write_orders.py` are relative to the YAML file that contains them, not to `databricks.yml`.

Result on CLI 1.31.0: validate without `catalog` or `schema` stops with `Error: no value assigned to required variable <name>` (it names one missing variable at a time). With both set, deploy creates the job, the run ends `TERMINATED SUCCESS`, and the schema holds `orders` with 3 rows (the `read_orders` task asserts it). Destroy deleted the job and left the table, as expected. Tested.

## 5. Options you need most often
Each block below is copied from [examples/](examples/), where it was deployed. A heading marked "(tested)" also ran.

### Task types
Why: pick the task that matches the code you have. One job in the example bundle runs all of them and ended `TERMINATED SUCCESS`. Tested.
- Notebook, Python script, SQL file, pipeline, for each, condition, run job: see the file below. Docs: [task types](https://docs.databricks.com/dev-tools/bundles/job-task-types), [configure a task](https://docs.databricks.com/jobs/configure-task), [for each](https://docs.databricks.com/jobs/for-each), [condition tasks](https://docs.databricks.com/jobs/conditional-tasks), [pipeline task](https://docs.databricks.com/jobs/pipeline), [SQL task](https://docs.databricks.com/jobs/sql), [Python script](https://docs.databricks.com/jobs/python-script).

```yaml
resources:
  schemas:
    examples:
      catalog_name: workspace
      name: dab_jobs_examples_${var.suffix}

  pipelines:
    numbers:
      name: dab-jobs-examples-numbers-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      libraries:
        - file:
            path: ../src/numbers.sql

  jobs:
    child:
      name: dab-jobs-examples-child-${var.suffix}
      tasks:
        - task_key: child
          notebook_task:
            notebook_path: ../src/hello.py
            base_parameters:
              message: "hello from the child job"

    task_types:
      name: dab-jobs-examples-task-types-${var.suffix}
      parameters:
        - name: mode
          default: full
      environments:
        - environment_key: serverless
          spec:
            environment_version: "4"
      tasks:
        - task_key: notebook
          notebook_task:
            notebook_path: ../src/hello.py
            base_parameters:
              message: "notebook task"
        - task_key: python_script
          environment_key: serverless
          spark_python_task:
            python_file: ../src/hello_script.py
            parameters: ["--mode", "{{job.parameters.mode}}"]
        - task_key: sql
          sql_task:
            warehouse_id: ${var.warehouse_id}
            file:
              path: ../src/query.sql
        - task_key: pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.numbers.id}
        - task_key: for_each
          for_each_task:
            inputs: '["a", "b", "c"]'
            concurrency: 2
            task:
              task_key: for_each_item
              notebook_task:
                notebook_path: ../src/item.py
                base_parameters:
                  item: "{{input}}"
        - task_key: check_mode
          condition_task:
            op: EQUAL_TO
            left: "{{job.parameters.mode}}"
            right: full
        - task_key: only_when_full
          depends_on:
            - task_key: check_mode
              outcome: "true"
          notebook_task:
            notebook_path: ../src/hello.py
            base_parameters:
              message: "ran because mode is full"
        - task_key: run_child
          run_job_task:
            job_id: ${resources.jobs.child.id}
```

Notes from the test:
- A SQL task needs a warehouse. A `lookup` on the warehouse name returned its ID.
- `condition_task` outputs `true` or `false`; downstream tasks pick one with `depends_on.outcome`.
- `run_job_task.job_id` takes `${resources.jobs.child.id}`, so the bundle controls the child.
- The pipeline in this example gets its own schema. Destroy keeps the tables of a deleted pipeline, and a new pipeline writing the same table fails until you release it ([finding](../pipelines/README.md#errors-we-hit)).

### Retries, timeouts, run_if, health, concurrency and queue
Why: make a job survive a flaky step, stop a runaway task, alert on long runs and control overlapping runs. Tested: deployed and run on CLI 1.31.0. Docs: [run if](https://docs.databricks.com/jobs/run-if), [retries](https://docs.databricks.com/jobs/repair-job-failures), [settings](https://docs.databricks.com/jobs/settings).

```yaml
resources:
  jobs:
    reliability:
      name: dab-jobs-examples-reliability-${var.suffix}
      max_concurrent_runs: 2
      queue:
        enabled: true
      timeout_seconds: 1800
      health:
        rules:
          - metric: RUN_DURATION_SECONDS
            op: GREATER_THAN
            value: 900
      tasks:
        - task_key: flaky
          max_retries: 1
          min_retry_interval_millis: 1000
          retry_on_timeout: true
          timeout_seconds: 300
          notebook_task:
            notebook_path: ../src/fail.py
        - task_key: cleanup
          depends_on:
            - task_key: flaky
          run_if: ALL_DONE
          notebook_task:
            notebook_path: ../src/hello.py
            base_parameters:
              message: "cleanup ran although flaky failed"
        - task_key: only_on_success
          depends_on:
            - task_key: flaky
          run_if: ALL_SUCCESS
          notebook_task:
            notebook_path: ../src/hello.py
```

Result: the failing task `flaky` ran twice (attempt 0 and 1, `max_retries: 1`). `cleanup` with `run_if: ALL_DONE` ran and succeeded. `only_on_success` with `run_if: ALL_SUCCESS` was skipped (`UPSTREAM_FAILED`). The health rule, the 1800 second job timeout and the 300 second task timeout were saved on the job and not triggered. `max_concurrent_runs: 2` and `queue.enabled: true` were saved as set. We also saw that a job without these settings still shows `queue.enabled: true` and `max_concurrent_runs: 4` after deploy.

### Environments on serverless
Why: serverless jobs pick their Python version and libraries through an environment version, not a cluster. Tested: `environment_version: "4"` for Python script tasks. Notebook tasks ran without an `environments` block. Docs: [environment versions](https://docs.databricks.com/release-notes/serverless/environment-version/), [serverless dependencies](https://docs.databricks.com/compute/serverless/dependencies).

```yaml
environments:
  - environment_key: serverless
    spec:
      environment_version: "4"
```

### Parameters, task parameters and dynamic value references
Why: pass values without editing code. Job parameters apply to the whole job; `base_parameters` and task `parameters` apply to one task. Tested. Docs: [parameters](https://docs.databricks.com/jobs/parameters), [dynamic value references](https://docs.databricks.com/jobs/dynamic-value-references), [task values](https://docs.databricks.com/jobs/task-values).

```yaml
resources:
  jobs:
    parameters:
      name: dab-jobs-examples-parameters-${var.suffix}
      parameters:
        - name: region
          default: north
      tasks:
        - task_key: producer
          notebook_task:
            notebook_path: ../src/producer.py
        - task_key: consumer
          depends_on:
            - task_key: producer
          notebook_task:
            notebook_path: ../src/consumer.py
            base_parameters:
              rows: "{{tasks.producer.values.rows}}"
              run_id: "{{job.run_id}}"
              job_id: "{{job.id}}"
              region: "{{job.parameters.region}}"
```

Result: the consumer received `rows=42` from the producer task value, plus the run ID, the job ID and the job parameter `region=north`.

### Notifications
Why: get told when a run fails. Tested: deployed and saved on the job; no mail was sent because the run succeeded. Docs: [notifications](https://docs.databricks.com/jobs/notifications).

```yaml
resources:
  jobs:
    notifications:
      name: dab-jobs-examples-notifications-${var.suffix}
      email_notifications:
        on_failure:
          - ${var.notify_email}
        no_alert_for_skipped_runs: true
      notification_settings:
        no_alert_for_skipped_runs: true
        no_alert_for_canceled_runs: true
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
```

Replace `you@example.com` with your address through `BUNDLE_VAR_notify_email`.

### Schedule, trigger and continuous
Why: start a job on time, when data changes, or all the time. A job can use only one of these. Tested: all four deployed with `pause_status: PAUSED` and were not fired. Docs: [schedules](https://docs.databricks.com/jobs/scheduled), [table update triggers](https://docs.databricks.com/jobs/trigger-table-update), [file arrival triggers](https://docs.databricks.com/jobs/file-arrival-triggers), [continuous jobs](https://docs.databricks.com/jobs/continuous).

```yaml
resources:
  jobs:
    on_schedule:
      name: dab-jobs-examples-schedule-${var.suffix}
      schedule:
        quartz_cron_expression: "0 0 6 * * ?"
        timezone_id: UTC
        pause_status: PAUSED
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py

    on_interval:
      name: dab-jobs-examples-periodic-${var.suffix}
      trigger:
        pause_status: PAUSED
        periodic:
          interval: 1
          unit: DAYS
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py

    on_table_update:
      name: dab-jobs-examples-table-update-${var.suffix}
      trigger:
        pause_status: PAUSED
        table_update:
          table_names:
            - samples.nyctaxi.trips
          condition: ANY_UPDATED
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py

    continuous:
      name: dab-jobs-examples-continuous-${var.suffix}
      continuous:
        pause_status: PAUSED
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
```

Development mode pauses schedules and triggers anyway. Set `pause_status: UNPAUSED` on purpose in production.

### git_source or workspace source
Why: run code straight from a Git repository instead of the uploaded bundle files. Tested: a job with `git_source` and `source: GIT` ran `TERMINATED SUCCESS` with a notebook that exists on the branch. The path below exists on `main` after this repository is pushed. Docs: [job settings](https://docs.databricks.com/jobs/settings).

```yaml
resources:
  jobs:
    from_git:
      name: dab-jobs-examples-git-${var.suffix}
      git_source:
        git_url: https://github.com/ven-nbondala-tf/declarative-automation-bundles-guides
        git_provider: gitHub
        git_branch: main
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: experiments/scope-test/src/hello
            source: GIT
```

If the notebook does not exist on the branch, the run fails, see [Errors we hit](#12-errors-we-hit).

### The job_run resource
Why: run a job as part of the deploy, for example a one-time load. Tested: deploy ran the child job once and printed `Output from job_runs.run_child_on_deploy: ... SUCCESS`. The docs list `job_runs` as a direct-engine resource ([engines](../core/engines.md)).

```yaml
resources:
  job_runs:
    run_child_on_deploy:
      job_id: ${resources.jobs.child.id}
```

## 6. Permissions for this object
Job permission levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_MANAGE_RUN`, `CAN_VIEW`, `IS_OWNER`. Top-level `permissions` accept `CAN_VIEW`, `CAN_MANAGE` and `CAN_RUN`. Tested with two test service principals that have no credentials ([experiments/permissions-test](../experiments/permissions-test/README.md)).

Per-job permissions:
```yaml
resources:
  jobs:
    view_job:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_VIEW
    manage_run_job:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_MANAGE_RUN
```
The permissions API showed `CAN_VIEW` and `CAN_MANAGE_RUN` on those jobs. Tested.

Top-level permissions:
```yaml
permissions:
  - service_principal_name: ${var.sp_b}
    level: ${var.top_level}
```
On a job without its own entry, top-level `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE` appeared as `CAN_VIEW`, `CAN_MANAGE_RUN` and `CAN_MANAGE`. A job that lists the same principal itself keeps its own level. Tested.

Owner, creator and run_as: in development and in production mode the deploying user is `IS_OWNER`, the creator and the `run_as` user; the `admins` group has `CAN_MANAGE (inherited)`. Production mode needs `run_as` and `permissions`, as in:
```yaml
targets:
  prod:
    mode: production
    run_as:
      user_name: ${workspace.current_user.userName}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
```
Tested.

`run_as` set to a service principal fails with `403 PERMISSION_DENIED` ("must have 'servicePrincipal.user' role on the service principal") until your user has the Service Principal User role on it. After granting it ([how](../core/permissions.md#run_as-a-service-principal-the-403-and-the-fix)) the job deployed in development and production mode: creator and `IS_OWNER` stayed the deploying user, `run_as` was the service principal. Tested.

## 7. Deploy from your machine
```bash
cd jobs
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
export BUNDLE_VAR_catalog=<catalog>
export BUNDLE_VAR_schema=<schema>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle run daily_sales
```
Why: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the job, run starts it and prints each task's output.

## 8. Deploy from GitHub with OAuth machine-to-machine
Workflow: `.github/workflows/jobs-oauth-m2m.yml`. It runs on `workflow_dispatch` only, with `contents: read`, one deploy at a time, and always ends with destroy. Add the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`, `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA` (the last two feed `BUNDLE_VAR_catalog` and `BUNDLE_VAR_schema`). Setup of the service principal: [auth](../auth/README.md). The service principal needs `USE CATALOG` on the catalog and `USE SCHEMA`, `CREATE TABLE`, `SELECT` and `MODIFY` on the schema. It does not need `CREATE SCHEMA`.

## 9. Deploy from GitHub with workload identity federation
Workflow: `.github/workflows/jobs-workload-identity.yml`, with `id-token: write` and `environment: dev`. Add the secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA`; no client secret. The federated identity needs the same grants on the schema as above. Setup of the federation policy: [auth](../auth/README.md).

## 10. Check it worked
```bash
databricks bundle summary
databricks bundle run daily_sales
```
The run output ends `TERMINATED SUCCESS`, and the `write_orders` task prints `wrote workspace.<schema>.orders`.

## 11. Update and destroy
Change the YAML and deploy again: the plan shows `update`. Remove everything with:
```bash
databricks bundle destroy --auto-approve
```
Destroy deletes the job and the uploaded files. The `orders` table stays; drop it with `DROP TABLE <catalog>.<schema>.orders`. `bundle validate` leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` ([commands](../core/commands.md#validate-creates-a-folder)).

## 12. Errors we hit
- A Python script task with no environment:
  ```
  Error: Missing required cluster or environment settings
  Task "python_script" requires a cluster or an environment to run.
  Specify one of the following fields: job_cluster_key, environment_key, existing_cluster_id, new_cluster.
  ```
  Fix: add `environments` and `environment_key`.
- A `git_source` notebook that is not on the branch:
  ```
  Unable to access the notebook "experiments/scope-test/src/hello" in the repository. Either it does not exist, or the identity used to run this job, <user>, lacks the required permissions.
  ```
  Fix: push the file, or correct the path.
- A pipeline task fails on the second deploy because the tables of the deleted pipeline were retained. Reproduced in a clean environment:
  ```
  Task pipeline failed with message: Workload failed, see run output for details.
  Update <id> has failed while trying to update table 'workspace.default.<table>'. Table `workspace`.`default`.`<table>` is already managed by pipeline <old-pipeline-id>. A table can be managed by only one pipeline at a time. If the pipeline was deleted recently, the table may still be associated with the original pipeline during the pipeline's restoration period.
  To manage the table from this pipeline and keep its data, move it to this pipeline by running `ALTER [MATERIALIZED VIEW | STREAMING TABLE] `workspace`.`default`.`<table>` SET TBLPROPERTIES('pipelines.pipelineId' = '<new-pipeline-id>')`, then start an update. See <docs-link> for requirements.
  Otherwise, use a different table name in this pipeline, or drop `workspace`.`default`.`<table>` if you no longer need its data.
  ```
  Fix: run the `ALTER` from the message with the new pipeline ID ([Move tables between pipelines](https://docs.databricks.com/ldp/move-table)), or give the pipeline its own schema, as the example does. Tested: the `ALTER` succeeded and the next run passed.
- `sync.exclude` patterns that match no file print `Warning: Pattern <name> does not match any files`. List only files that exist.

## 13. References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Job resource and task types](https://docs.databricks.com/dev-tools/bundles/job-task-types)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Lakeflow Jobs](https://docs.databricks.com/jobs/configure-job)
