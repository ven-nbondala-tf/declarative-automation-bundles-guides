# Jobs: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

This is the complete guide to Lakeflow Jobs in a bundle (formerly Databricks Asset Bundles). It starts with one realistic job you can deploy as it is, then covers every option worth knowing, each with YAML, why you would use it and a link to the documentation. Every field the `jobs` resource accepts is listed in [REFERENCE.md](REFERENCE.md).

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

Result on CLI 1.31.0: validate without `catalog` or `schema` stops with `Error: no value assigned to required variable <name>` (it names one missing variable at a time). With both set, deploy creates the job, the run ends `TERMINATED SUCCESS`, and the schema holds `orders` with 3 rows (the `read_orders` task asserts it). Destroy deleted the job and left the table, as expected.

## 5. Options you need most often
Blocks under a heading marked "(tested)" are copied from [examples/](examples/), where they were deployed on CLI 1.31.0. The other blocks come from the linked documentation.

### Task types (tested)
Your nightly load starts with a notebook, cleans data with a SQL file, refreshes a pipeline and calls a second job, so each step needs its own task type. One job in the example bundle runs all of them and ended `TERMINATED SUCCESS`. Docs: [task types](https://docs.databricks.com/dev-tools/bundles/job-task-types), [configure a task](https://docs.databricks.com/jobs/configure-task), [for each](https://docs.databricks.com/jobs/for-each), [condition tasks](https://docs.databricks.com/jobs/conditional-tasks), [pipeline task](https://docs.databricks.com/jobs/pipeline), [SQL task](https://docs.databricks.com/jobs/sql), [Python script](https://docs.databricks.com/jobs/python-script).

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

Notes from the run:
- A SQL task needs a warehouse. A `lookup` on the warehouse name returned its ID.
- `condition_task` outputs `true` or `false`; downstream tasks pick one with `depends_on.outcome`.
- `run_job_task.job_id` takes `${resources.jobs.child.id}`, so the bundle controls the child.
- The pipeline in this example gets its own schema. Destroy keeps the tables of a deleted pipeline, and a new pipeline writing the same table fails until you release it ([finding](../pipelines/README.md#12-errors-we-hit)).

### Retries, timeouts, run_if, health, concurrency and queue (tested)
A step calls an API that fails now and then, and a cleanup step must run whatever happens. Retries absorb the flaky call, timeouts stop a runaway task, and `run_if` lets the cleanup run after a failure. Docs: [run if](https://docs.databricks.com/jobs/run-if), [retries](https://docs.databricks.com/jobs/repair-job-failures), [settings](https://docs.databricks.com/jobs/settings).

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

The failing task `flaky` ran twice, attempt 0 and attempt 1, because `max_retries` is 1. `cleanup` with `run_if: ALL_DONE` ran and succeeded, and `only_on_success` with `run_if: ALL_SUCCESS` was skipped with `UPSTREAM_FAILED`. The health rule, the 1800 second job timeout and the 300 second task timeout were saved on the job and never triggered. `max_concurrent_runs: 2` and `queue.enabled: true` were saved as set. A job without these settings still shows `queue.enabled: true` and `max_concurrent_runs: 4` after deploy.

### Environments on serverless (tested)
Your Python script needs a known Python version and a fixed set of libraries, and serverless has no cluster to configure, so you pick an environment version. `environment_version: "4"` worked for Python script tasks, and notebook tasks ran without an `environments` block. Docs: [environment versions](https://docs.databricks.com/release-notes/serverless/environment-version/), [serverless dependencies](https://docs.databricks.com/compute/serverless/dependencies).

```yaml
environments:
  - environment_key: serverless
    spec:
      environment_version: "4"
```

### Serverless dependencies from PyPI (tested)
Your script formats a table with a package that is not preinstalled, so you list it in the environment. The `dependencies` list takes pip requirements, and the task printed the formatted table. Docs: [serverless dependencies](https://docs.databricks.com/compute/serverless/dependencies).

```yaml
environments:
  - environment_key: with_tabulate
    spec:
      environment_version: "4"
      dependencies:
        - tabulate
tasks:
  - task_key: table
    environment_key: with_tabulate
    spark_python_task:
      python_file: ../src/deps_script.py
```

### Python wheel task with an artifact (tested)
Your team keeps shared code in a package, and the job should run the version in the repository, not one someone uploaded by hand. The `artifacts` section builds the wheel on deploy, and the environment installs it from the local path. The run printed `hello bundles from dab_wheel 0.1.0`. The build command must run in your shell, here `python -m build --wheel` with the `build` package installed. Docs: [Python wheel](https://docs.databricks.com/dev-tools/bundles/python-wheel), [artifacts](https://docs.databricks.com/dev-tools/bundles/settings).

```yaml
# databricks.yml
artifacts:
  dab_wheel:
    type: whl
    path: ./wheel
    build: python -m build --wheel
```
```yaml
# resources/serverless_options.yml
resources:
  jobs:
    wheel:
      name: dab-jobs-examples-wheel-${var.suffix}
      environments:
        - environment_key: with_wheel
          spec:
            environment_version: "4"
            dependencies:
              - ../wheel/dist/*.whl
      tasks:
        - task_key: run_wheel
          environment_key: with_wheel
          python_wheel_task:
            package_name: dab_wheel
            entry_point: main
            parameters: ["bundles"]
```
The package is in [examples/wheel](examples/wheel/pyproject.toml); `main` is a console script that `entry_point` names.

### Classic compute: job clusters and new_cluster
Your job needs a GPU, a custom init script or a specific Spark configuration that serverless does not offer, so it runs on a cluster the job creates for each run. Define the cluster once under `job_clusters` and share it between tasks, or give one task its own `new_cluster`. Libraries attach to the task. Docs: [job compute](https://docs.databricks.com/jobs/compute), [task types and cluster keys](https://docs.databricks.com/dev-tools/bundles/job-task-types), [compute configuration](https://docs.databricks.com/compute/configure).

```yaml
resources:
  jobs:
    classic:
      name: classic-compute-job
      job_clusters:
        - job_cluster_key: shared
          new_cluster:
            spark_version: 16.4.x-scala2.13
            node_type_id: <node-type>
            num_workers: 2
      tasks:
        - task_key: shared_cluster_task
          job_cluster_key: shared
          notebook_task:
            notebook_path: ../src/hello.py
          libraries:
            - pypi:
                package: tabulate
        - task_key: own_cluster_task
          new_cluster:
            spark_version: 16.4.x-scala2.13
            node_type_id: <node-type>
            num_workers: 1
          notebook_task:
            notebook_path: ../src/hello.py
```

### performance_target for serverless jobs (tested)
A job that feeds a morning report can start slower and cost less, while a job a person waits for should start fast. `performance_target: STANDARD` trades start-up time for cost; `PERFORMANCE_OPTIMIZED` is the faster option. The job deployed and ran with `STANDARD`, and the saved job showed `performance_target = STANDARD`. Docs: [serverless jobs](https://docs.databricks.com/jobs/run-serverless-jobs).

```yaml
resources:
  jobs:
    performance:
      name: dab-jobs-examples-performance-${var.suffix}
      performance_target: STANDARD
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
```

### Parameters, task parameters and dynamic value references (tested)
The same job runs for several regions, and a downstream task needs a value from an upstream one. Job parameters apply to the whole job; `base_parameters` and task `parameters` apply to one task. Docs: [parameters](https://docs.databricks.com/jobs/parameters), [dynamic value references](https://docs.databricks.com/jobs/dynamic-value-references), [task values](https://docs.databricks.com/jobs/task-values).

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

The consumer received `rows=42` from the producer task value, plus the run ID, the job ID and the job parameter `region=north`.

### Notifications (tested)
You want an email when the nightly job fails, and a different alert when one important task fails. Use `notification_settings` to say which runs count and `email_notifications` for the addresses; the same two keys work per task. Docs: [notifications](https://docs.databricks.com/jobs/notifications).

```yaml
resources:
  jobs:
    notifications:
      name: dab-jobs-examples-notifications-${var.suffix}
      notification_settings:
        no_alert_for_skipped_runs: true
        no_alert_for_canceled_runs: true
      email_notifications:
        on_failure:
          - ${var.notify_email}
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
        - task_key: per_task
          depends_on:
            - task_key: hello
          email_notifications:
            on_failure:
              - ${var.notify_email}
          notification_settings:
            no_alert_for_skipped_runs: true
          notebook_task:
            notebook_path: ../src/hello.py
```

Set the address with `BUNDLE_VAR_notify_email=<address>`. The job and the per-task settings deployed, and no mail was sent because the run succeeded. Alert skipping is set in `notification_settings`; the older `email_notifications.no_alert_for_skipped_runs` is deprecated.

### Webhook notifications
Your team reads alerts in a chat tool, so failures should go to a notification destination instead of an inbox. An admin creates the destination once in the workspace, and the job refers to its ID. Docs: [notification destinations](https://docs.databricks.com/admin/workspace-settings/notification-destinations), [job notifications](https://docs.databricks.com/jobs/notifications).

```yaml
resources:
  jobs:
    with_webhook:
      name: job-with-webhook
      webhook_notifications:
        on_failure:
          - id: <notification-destination-id>
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
```

### Schedule, trigger, file arrival and continuous (tested)
A report must be ready at 6 am, another job should run when new data lands, and a third should never stop. A job can use only one of schedule, trigger or continuous. All five jobs below deployed with `pause_status: PAUSED` and were not fired. The file arrival trigger watches a volume path, so the example bundle creates a volume. Docs: [schedules](https://docs.databricks.com/jobs/scheduled), [table update triggers](https://docs.databricks.com/jobs/trigger-table-update), [file arrival triggers](https://docs.databricks.com/jobs/file-arrival-triggers), [continuous jobs](https://docs.databricks.com/jobs/continuous).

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

    on_file_arrival:
      name: dab-jobs-examples-file-arrival-${var.suffix}
      trigger:
        pause_status: PAUSED
        file_arrival:
          url: /Volumes/workspace/${resources.schemas.examples.name}/${resources.volumes.inbox.name}/
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py

  volumes:
    inbox:
      catalog_name: workspace
      schema_name: ${resources.schemas.examples.name}
      name: inbox
```

Development mode pauses schedules and triggers anyway. Set `pause_status: UNPAUSED` on purpose in production.

### dbt task
Your analytics team keeps a dbt project and wants it to run on a warehouse as one step of a job. The task lists the dbt commands and the warehouse, and the environment or library supplies `dbt-databricks`. Docs: [dbt task](https://docs.databricks.com/jobs/dbt), [task types](https://docs.databricks.com/dev-tools/bundles/job-task-types).

```yaml
resources:
  jobs:
    my-dbt-job:
      name: my-dbt-job
      tasks:
        - task_key: my-dbt-task
          dbt_task:
            commands:
              - 'dbt deps'
              - 'dbt seed'
              - 'dbt run'
            project_directory: /Users/<user>/Testing
            warehouse_id: <warehouse-id>
          libraries:
            - pypi:
                package: 'dbt-databricks>=1.0.0,<2.0.0'
```

### JAR task
Your service is written in Scala or Java and ships as a JAR, so the job runs its main class. The JAR lives in a Unity Catalog volume and attaches as a library. Docs: [JAR jobs](https://docs.databricks.com/jobs/jar), [task types](https://docs.databricks.com/dev-tools/bundles/job-task-types).

```yaml
resources:
  jobs:
    my-jar-job:
      name: my-jar-job
      tasks:
        - task_key: my-jar-task
          spark_jar_task:
            main_class_name: org.example.com.Main
          libraries:
            - jar: /Volumes/<catalog>/<schema>/<volume>/my-project-0.1.0-SNAPSHOT.jar
```

### git_source or workspace source (tested)
Your code is reviewed in Git and the job should always run the branch, not a copy someone uploaded. A job with `git_source` and `source: GIT` ran `TERMINATED SUCCESS` with a notebook that exists on the branch. Docs: [job settings](https://docs.databricks.com/jobs/settings).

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

### The job_run resource (tested)
You need a one-time backfill after the first deploy. The `job_runs` resource runs a job as part of the deploy; the deploy printed `Output from job_runs.run_child_on_deploy: ... SUCCESS`. The docs list `job_runs` as a direct-engine resource ([engines](../core/engines.md)).

```yaml
resources:
  job_runs:
    run_child_on_deploy:
      job_id: ${resources.jobs.child.id}
```

## 6. Permissions for this object
Job permission levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_MANAGE_RUN`, `CAN_VIEW`, `IS_OWNER`. Top-level `permissions` accept `CAN_VIEW`, `CAN_MANAGE` and `CAN_RUN`. Tested with two test service principals that have no credentials ([experiments/permissions-test](../experiments/permissions-test/README.md)).

Per-job permissions (tested):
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
The permissions API showed `CAN_VIEW` and `CAN_MANAGE_RUN` on those jobs.

Top-level permissions (tested):
```yaml
permissions:
  - service_principal_name: ${var.sp_b}
    level: ${var.top_level}
```
On a job without its own entry, top-level `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE` appeared as `CAN_VIEW`, `CAN_MANAGE_RUN` and `CAN_MANAGE`. A job that lists the same principal itself keeps its own level.

Production: a service principal runs the jobs (tested). Production mode needs `run_as` and `permissions`. A service principal as `run_as` keeps runs independent of any person. The deploying user needs the Service Principal User role on it, and the principal needs access to the workspace and to the data the job reads ([how to grant the role](../core/permissions.md#run_as-a-service-principal-the-403-and-the-fix), [roles page](https://docs.databricks.com/security/auth/access-control/service-principal-acl)).
```yaml
targets:
  prod:
    mode: production
    variables:
      run_as_sp:
        lookup:
          service_principal: dab-jobs-examples-prod-sp
    run_as:
      service_principal_name: ${var.run_as_sp}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
      - service_principal_name: ${var.run_as_sp}
        level: CAN_VIEW
```
The variable `run_as_sp` is declared at the top level without a default, and each other target sets it to a placeholder. A lookup finds the principal by name, so the repository holds no application ID, and a deploy to prod stops with `failed to resolve service-principal` if the principal does not exist. With this target the deploying user stayed creator and `IS_OWNER` and the service principal was `run_as`; a job that ran as the principal ended `TERMINATED SUCCESS`. The principal first failed with `The user '<application-id>' does not have access to Databricks Workspace.` until it was added to the workspace.

For a quick personal test of production mode, without a service principal (tested):
```yaml
targets:
  prod_personal:
    mode: production
    run_as:
      user_name: ${workspace.current_user.userName}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
```
Both targets are in [examples/databricks.yml](examples/databricks.yml). In development and production mode the deploying user is `IS_OWNER` and the creator, and the `admins` group has `CAN_MANAGE (inherited)`.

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
Workflow: `.github/workflows/jobs-oauth-m2m.yml`. It runs on `workflow_dispatch` only, with `contents: read`, one deploy at a time, and always ends with destroy. Add the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`, and the repository variables (not secrets) `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA`, which feed `BUNDLE_VAR_catalog` and `BUNDLE_VAR_schema`. Setup of the service principal: [auth](../auth/README.md). The service principal needs `USE CATALOG` on the catalog and `USE SCHEMA`, `CREATE TABLE`, `SELECT` and `MODIFY` on the schema. It does not need `CREATE SCHEMA`.
Result (tested): the workflow ran validate, deploy, run and destroy, all four steps succeeded, the run ended `TERMINATED SUCCESS` and the `write_orders` task wrote the table, and destroy deleted the resources.

### Smallest tested scopes for this bundle
Tested with the [scope test](../experiments/scope-test/README.md): with the scopes in the profile on an all-apis secret, and with a secret limited to the same scopes.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `workspace,jobs` | OK | OK | OK | OK |

`workspace` is needed first, because validate reads workspace files. `all-apis` works for every bundle and is the simple fallback. Profile setup is in [auth](../auth/README.md#scopes-for-bundle-deploys-tested).

## 9. Deploy from GitHub with workload identity federation
Databricks documents this as [OAuth token federation for GitHub Actions](https://docs.databricks.com/dev-tools/auth/provider-github): the CLI fetches a GitHub token and exchanges it for a Databricks token, so no Databricks secret is stored. A federation policy on the service principal must match the token's issuer, subject and audience. Workflow: `.github/workflows/jobs-workload-identity.yml`, with `id-token: write` and `environment: dev`. Add the secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, and the repository variables `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA`; no client secret. The federated identity needs the same grants on the schema as above. The policy values, and the error you get without a matching policy, are in [auth](../auth/README.md#workload-identity-federation-github-actions-without-a-stored-secret).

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
- A variable with no default that nothing sets stops validate: `Error: no value assigned to required variable <name>`. Set it with `--var` or `BUNDLE_VAR_<name>`.
- A service principal as `run_as` can fail twice: with `403 PERMISSION_DENIED ... must have 'servicePrincipal.user' role` until you hold that role on it, and with `The user '<application-id>' does not have access to Databricks Workspace.` until it is added to the workspace. See [troubleshooting](../core/troubleshooting.md).
- `sync.exclude` patterns that match no file print `Warning: Pattern <name> does not match any files`. List only files that exist.

## 13. References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Job resource and task types](https://docs.databricks.com/dev-tools/bundles/job-task-types)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Lakeflow Jobs](https://docs.databricks.com/jobs/configure-job)
