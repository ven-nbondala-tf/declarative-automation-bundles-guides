# Pipelines: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

This is the complete guide to Lakeflow Spark Declarative Pipelines in a bundle (formerly Databricks Asset Bundles). It starts with one pipeline you can deploy as it is, then covers the options worth knowing, each with YAML, why you would use it and a link to the documentation. Every field the `pipelines` resource accepts is listed in [REFERENCE.md](REFERENCE.md).

## 1. What it deploys
The main bundle in this folder creates one serverless pipeline that builds a materialized view, `dab_pipelines_numbers`, from a SQL file into a schema you already have. `bundle destroy` removes the pipeline and, because the pipeline sets `cascade_on_destroy: true`, its table.

The bundle in [examples/](examples/README.md) holds one pipeline per option below, so each option can be deployed and run on its own.

## 2. Prerequisites
- Databricks CLI 1.31.0, signed in with `databricks auth login` ([auth](../auth/README.md)).
- An existing Unity Catalog schema, with `USE CATALOG` on its catalog and `USE SCHEMA`, `CREATE TABLE` and `CREATE MATERIALIZED VIEW` on the schema. The bundle takes `catalog` and `schema` variables with no defaults, so a deploy fails with a clear error if you forget them.
- Permission to create pipelines.
- A clean shell: no `DATABRICKS_TOKEN`, `DATABRICKS_HOST` or `BUNDLE_VAR_*` left over ([why](../core/variables-and-targets.md#two-traps-in-your-shell)).

## 3. Folder layout
```
pipelines/
├── databricks.yml            bundle name, variables, include, sync, targets
├── resources/numbers.yml     the pipeline
├── src/numbers.sql           the materialized view
├── examples/                 one small pipeline per option, its own bundle
├── REFERENCE.md              every field, generated
└── tested-fields.txt         fields we tested, read by the generator
```

## 4. databricks.yml explained line by line
```yaml
# Pipelines: one serverless pipeline that builds a materialized view from a SQL file, in a schema that already exists.
bundle:
  name: dab-pipelines

variables:
  suffix:
    description: Short unique text added to names so repeated runs do not collide.
    default: demo
  catalog:
    description: Unity Catalog catalog of an existing schema. No default, so a deploy fails if it is missing.
  schema:
    description: Existing Unity Catalog schema the pipeline publishes to. No default, so a deploy fails if it is missing.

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

- `variables.catalog` and `variables.schema`: where the pipeline publishes. They have no default on purpose: a deploy without them stops at validate instead of writing somewhere you did not choose. Set them with `BUNDLE_VAR_catalog=<catalog>` and `BUNDLE_VAR_schema=<schema>` or `--var`.
- `variables.suffix`: a short text added to the name so two people or two runs never collide.
- `include: resources/*.yml`: one file per resource group keeps `databricks.yml` short.
- `sync.exclude`: without it `bundle deploy` uploads the README and the reference to the workspace. The pipelines project went from 4 files to 2 after adding it.
- `targets.dev.mode: development`: prefixes the pipeline name with `[dev <short name>]` and saves the pipeline with `development: true` ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).
- `workspace.root_path` with `${var.suffix}`: gives every run its own folder and state.

The pipeline file:
```yaml
resources:
  pipelines:
    numbers:
      name: dab-pipelines-numbers-${var.suffix}
      serverless: true
      catalog: ${var.catalog}
      schema: ${var.schema}
      # Delete the tables together with the pipeline on destroy.
      cascade_on_destroy: true
      libraries:
        - file:
            path: ../src/numbers.sql
```

- `serverless: true`: runs on serverless compute. The saved pipeline showed `edition ADVANCED`, which serverless requires.
- `catalog` and `schema`: the default location for tables the SQL file creates. See "Catalog and schema" below.
- `cascade_on_destroy: true`: delete the tables together with the pipeline on destroy. See "Destroy, cascade and the restoration period".
- `libraries[].file.path`: the source file. Paths are relative to the YAML file that holds them.

The source:
```sql
CREATE MATERIALIZED VIEW dab_pipelines_numbers
AS SELECT id, id * id AS square FROM range(5);
```

Result on CLI 1.31.0: validate without `catalog` or `schema` stops with `Error: no value assigned to required variable <name>` (one name at a time). With both set, deploy creates the pipeline, `bundle run numbers` ends with `Update ... is COMPLETED`, and the table holds 5 rows. Destroy deleted the pipeline, and the table was gone shortly afterwards (it was still listed when checked right after destroy returned). Tested.

## 5. Options you need most often
Blocks under a heading marked "(tested)" are copied from [examples/](examples/), where they were deployed on CLI 1.31.0. The other blocks come from the linked documentation.

### Catalog and schema (tested)
Your team publishes bronze, silver and gold tables to different schemas, and each environment has its own catalog. `catalog` and `schema` set the default location, so a bare table name lands there. A table named with three parts, `<catalog>.<schema>.<table>`, goes to that schema instead of the default. Use `schema` and `catalog`; the older `target` field is the legacy form ([Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog), [pipeline settings](https://docs.databricks.com/ldp/configure-pipeline)).

In the examples bundle the bundle creates the schema and the pipelines publish to it:
```yaml
resources:
  schemas:
    examples:
      catalog_name: workspace
      name: dab_pipelines_examples_${var.suffix}
```
In development mode the schema name gets the prefix `dev_<short name>_`, and `${resources.schemas.examples.name}` carries the prefixed name into the pipelines.

### SQL and Python sources, notebooks and globs (tested)
Some of your logic is SQL and some is Python, and you want one pipeline over both. List each file under `libraries`, or point a `glob` at a folder. One pipeline ran a SQL file and a Python file together (`sql_numbers` with 5 rows and `python_orders` with 10), and a glob pipeline picked up every file under `src/transformations/` (`glob_numbers`, 5 rows). `glob` is a public preview field in the schema; `notebook.path` (a notebook in the workspace) is also available. Docs: [develop pipeline code](https://docs.databricks.com/ldp/develop), [pipeline settings](https://docs.databricks.com/ldp/configure-pipeline).

```yaml
resources:
  schemas:
    examples:
      catalog_name: workspace
      name: dab_pipelines_examples_${var.suffix}

  volumes:
    landing:
      catalog_name: workspace
      schema_name: ${resources.schemas.examples.name}
      name: landing

  pipelines:
    multi_source:
      name: dab-pipelines-examples-multi-source-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      libraries:
        - file:
            path: ../src/numbers.sql
        - file:
            path: ../src/orders.py

    glob_sources:
      name: dab-pipelines-examples-glob-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      libraries:
        - glob:
            include: ../src/transformations/**

    streaming:
      name: dab-pipelines-examples-streaming-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      configuration:
        landing_path: /Volumes/workspace/${resources.schemas.examples.name}/${resources.volumes.landing.name}/
      libraries:
        - file:
            path: ../src/stream.sql
```
```python
from pyspark import pipelines as dp


@dp.table(name="python_orders")
def python_orders():
    return spark.sql("SELECT id, id % 2 AS is_odd FROM range(10)")
```

### Streaming tables from files (tested)
New CSV files land in a volume all day and you want each file read once. A streaming table with `read_files` reads new files incrementally. The example passes the landing path through `configuration` and reads it as `${landing_path}` in SQL. After one file was uploaded, the table held its 2 rows. Docs: [streaming tables](https://docs.databricks.com/ldp/streaming-tables), [load data](https://docs.databricks.com/ldp/load).

```sql
CREATE STREAMING TABLE landed_orders
AS SELECT * FROM STREAM read_files('${landing_path}', format => 'csv', header => true);
```

### Expectations (tested)
Bad rows should be dropped or should stop the update, depending on how bad they are. An expectation is a named rule on a table: `EXPECT` keeps the row and records a violation, `ON VIOLATION DROP ROW` drops it, and `ON VIOLATION FAIL UPDATE` stops the update. In Python, `@dp.expect`, `@dp.expect_or_drop` and `@dp.expect_or_fail` do the same. Docs: [expectations](https://docs.databricks.com/ldp/expectations).

```yaml
resources:
  pipelines:
    expectations:
      name: dab-pipelines-examples-expectations-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      libraries:
        - file:
            path: ../src/orders_expectations.sql
        - file:
            path: ../src/expectations.py

    failing_expectation:
      name: dab-pipelines-examples-failing-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      libraries:
        - file:
            path: ../src/fail_orders.sql
```
```sql
CREATE MATERIALIZED VIEW clean_orders (
  CONSTRAINT positive_amount EXPECT (amount > 0) ON VIOLATION DROP ROW,
  CONSTRAINT has_id EXPECT (id IS NOT NULL)
)
AS SELECT * FROM VALUES (1, 10.0), (2, -5.0), (3, 7.5), (CAST(NULL AS INT), 3.0) AS t(id, amount);
```
```python
from pyspark import pipelines as dp


@dp.table(name="python_regions")
@dp.expect_or_drop("valid_region", "region IN ('north', 'south')")
def python_regions():
    return spark.sql("SELECT * FROM VALUES ('north', 1), ('west', 2), ('south', 3) AS t(region, n)")
```

The pipeline publishes its event log to a table (`event_log` in the YAML above). Read the passed and failed record counts for each expectation from it:
```sql
SELECT expectation.dataset, expectation.name,
       SUM(expectation.passed_records) AS passed_records,
       SUM(expectation.failed_records) AS failed_records
FROM (
  SELECT explode(from_json(
           details:flow_progress.data_quality.expectations,
           'array<struct<name:string,dataset:string,passed_records:bigint,failed_records:bigint>>')) AS expectation
  FROM <catalog>.<schema>.expectations_event_log
  WHERE event_type = 'flow_progress'
    AND details:flow_progress.data_quality.expectations IS NOT NULL
)
GROUP BY ALL
ORDER BY 1, 2
```
Result of one update:

| Dataset | Expectation | Passed | Failed |
|---|---|---|---|
| `clean_orders` | `has_id` | 3 | 1 |
| `clean_orders` | `positive_amount` | 3 | 1 |
| `python_regions` | `valid_region` | 2 | 1 |

`positive_amount` and `valid_region` drop the failing row, and `has_id` only records it, because a plain `EXPECT` keeps the row ([expectations](https://docs.databricks.com/ldp/expectations)). The pipeline with `FAIL UPDATE` ended `FAILED`; see Errors we hit for the message.

### Configuration, event log, notifications and tags (tested)
You want one pipeline to behave differently per environment, to keep its event log in a table you can query, and to email the team when an update fails. `configuration` passes string settings that code reads with `spark.conf.get` or `${key}`. `event_log` publishes the event log as a Unity Catalog table. `notifications` emails recipients on the alerts you list. `channel` picks the runtime channel: `CURRENT` (default) or `PREVIEW`. All of it deployed and ran; the Python table returned `hello from configuration` and the event log table held rows. No mail was sent because the update succeeded. Docs: [pipeline settings](https://docs.databricks.com/ldp/configure-pipeline), [monitor pipelines](https://docs.databricks.com/ldp/observability), [event log](https://docs.databricks.com/ldp/monitor-event-logs).

```yaml
resources:
  pipelines:
    configured:
      name: dab-pipelines-examples-configured-${var.suffix}
      serverless: true
      catalog: workspace
      schema: ${resources.schemas.examples.name}
      cascade_on_destroy: true
      channel: CURRENT
      configuration:
        example.greeting: hello from configuration
      tags:
        project: dab-guides
      event_log:
        catalog: workspace
        schema: ${resources.schemas.examples.name}
        name: configured_event_log
      notifications:
        - email_recipients:
            - ${var.notify_email}
          alerts:
            - on-update-failure
            - on-update-fatal-failure
      libraries:
        - file:
            path: ../src/configured.py
```
```python
from pyspark import pipelines as dp


@dp.table(name="configured_value")
def configured_value():
    value = spark.conf.get("example.greeting")
    return spark.sql(f"SELECT '{value}' AS greeting")
```
Set the address with `BUNDLE_VAR_notify_email=<address>`.

### Serverless or classic compute
Serverless is the default choice: no cluster to size, and the pipeline starts quickly. Use classic compute only when you need something serverless does not offer, such as specific instance types or an init script. A classic pipeline sets `serverless: false` and lists `clusters`; `label` says whether a setting applies to the `updates` cluster, the `maintenance` cluster or `default` (both). Enhanced autoscaling is the recommended mode. Docs: [configure compute](https://docs.databricks.com/ldp/configure-compute), [pipeline settings](https://docs.databricks.com/ldp/configure-pipeline).

```yaml
resources:
  pipelines:
    classic:
      name: classic-pipeline
      serverless: false
      catalog: <catalog>
      schema: <schema>
      photon: true
      clusters:
        - label: default
          autoscale:
            min_workers: 1
            max_workers: 4
            mode: ENHANCED
        - label: updates
          node_type_id: <node-type>
      libraries:
        - file:
            path: ../src/numbers.sql
```

### Development and production mode (tested)
While you edit a pipeline you want fast feedback and your own copy; in production you want the real name, a fixed owner and no surprises. The bundle's development mode prefixes the name with `[dev <short name>]` and saves the pipeline with `development: true`; production mode saved the pipeline without the flag and without a prefix. Production mode also asks for `run_as` and `permissions`, as for jobs ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)). The schema marks the pipeline-level `development` field as deprecated in favor of a per-update setting.

```yaml
targets:
  prod_personal:
    mode: production
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/prod-personal-${var.suffix}
    run_as:
      user_name: ${workspace.current_user.userName}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
```
Both targets are in [examples/databricks.yml](examples/databricks.yml) and were deployed and destroyed.

### Triggered or continuous
A triggered pipeline refreshes its tables with the data available and stops, so you pay for compute only during the update. A continuous pipeline keeps tables fresh at the cost of an always-running cluster. Triggered is the default, and the docs recommend running a pipeline on a schedule from a job, or continuously from a continuous job, instead of the pipeline's own `continuous` field, which the schema marks deprecated. Docs: [pipeline settings](https://docs.databricks.com/ldp/configure-pipeline), [pipeline task in a job](https://docs.databricks.com/jobs/pipeline). The job side is in the [jobs guide](../jobs/README.md#task-types-tested).

```yaml
resources:
  pipelines:
    numbers:
      continuous: true
```

### Full refresh and selective refresh (tested)
A bug in your logic corrupted a table and you want to rebuild it from the source, or you changed one table and want to refresh only that one. A normal update refreshes everything. `--full-refresh-all` reprocesses all data in all tables, `--full-refresh <tables>` does so for the named tables, and `--refresh <tables>` refreshes only the named tables incrementally. A full refresh of a streaming table clears its data and checkpoints, so it re-reads the source; check that the source still holds all the data first. Docs: [pipeline updates](https://docs.databricks.com/ldp/updates).

```bash
databricks bundle run multi_source
databricks bundle run multi_source --full-refresh-all
databricks bundle run multi_source --refresh sql_numbers
databricks bundle run multi_source --full-refresh sql_numbers
```
The updates API recorded each run: the plain run had no selection, `--full-refresh-all` showed `full_refresh: true`, `--refresh` showed `refresh_selection: [sql_numbers]` and `--full-refresh` showed `full_refresh_selection: [sql_numbers]`. All four ended `COMPLETED`.

### Destroy, cascade and the restoration period (tested)
Deleting a pipeline raises a question: do its tables go too? Retaining the tables is documented: deleting a Unity Catalog pipeline in the default publishing mode keeps its materialized views, streaming tables and views, which stay queryable but stop updating until you move them into an active pipeline ([Use Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog)). The bundle field `cascade_on_destroy` is meant to control it. Two runs of the same pipeline, one table each:

| | `cascade_on_destroy` not set | `cascade_on_destroy: true` |
|---|---|---|
| Destroy message | "This action will result in the deletion of the following Lakeflow Spark Declarative Pipelines along with the Streaming Tables (STs) and Materialized Views (MVs) managed by them. Set 'cascade_on_destroy: false' on a pipeline to retain datasets on pipeline deletion" | the same message |
| Table right after destroy | listed | listed |
| Table later | still there 60 seconds after, and on every later check | deleted shortly after destroy returned |

The messages are identical, but the outcomes differ. With the field not set, the message says the tables are deleted and they are kept. The schema description says the field "Defaults to true (the server default)", which disagrees with the run: the kept tables match the documented retention, not a default of `true`. With `cascade_on_destroy: false` the message reads "The Streaming Tables (STs) and Materialized Views (MVs) managed by them are retained, as 'cascade_on_destroy' is set to false", and the table stays. Set `true` to delete the tables with the pipeline, or `false` to keep them on purpose and get an accurate message.

While a retained table is tied to the deleted pipeline, a new pipeline writing the same table fails (error text under Errors we hit). The documented fix, tested once: move the table to the new pipeline with `ALTER MATERIALIZED VIEW <table> SET TBLPROPERTIES("pipelines.pipelineId"="<new-pipeline-id>")` ([Move tables between pipelines](https://docs.databricks.com/ldp/move-table)). It succeeded even though the old pipeline was already deleted, and the next update completed. The docs give no length for the restoration period.

### Other settings from the documentation
- `root_path`, `parent_path`, `environment` (dependencies for the pipeline), `parameters`, `budget_policy_id`, `usage_policy_id`, `lifecycle` and `run_as` are described in [REFERENCE.md](REFERENCE.md); the schema marks several as preview or beta.
- Run a pipeline from a job with a pipeline task: [jobs guide](../jobs/README.md#task-types-tested), [pipeline task](https://docs.databricks.com/jobs/pipeline).

## 6. Permissions for this object
Pipeline levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_RUN`, `CAN_VIEW`, `IS_OWNER`. Tested with two test service principals that have no credentials ([experiments/permissions-test](../experiments/permissions-test/README.md)).

Per-pipeline permissions (tested):
```yaml
resources:
  pipelines:
    view_pl:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_VIEW
    run_pl:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_RUN
```
The permissions API showed `CAN_VIEW` and `CAN_RUN` on those pipelines.

Top-level permissions (tested): a top-level entry with `CAN_VIEW`, `CAN_RUN` or `CAN_MANAGE` appeared on a pipeline without its own entry as `CAN_VIEW`, `CAN_RUN` or `CAN_MANAGE`. A pipeline that lists the same principal keeps its own level.

Owner and run_as (tested): the deploying user is the creator and `IS_OWNER`, and `admins` has `CAN_MANAGE (inherited)`. A pipeline with `run_as.service_principal_name` showed that principal as `run_as` while the deploying user stayed creator and owner. Deploying needs the Service Principal User role on the principal ([how to grant it](../core/permissions.md#run_as-a-service-principal-the-403-and-the-fix)). The pipeline docs say `run_as` also changes the owner of the tables the pipeline creates ([pipeline settings](https://docs.databricks.com/ldp/configure-pipeline)).
```yaml
resources:
  pipelines:
    run_as_pl:
      run_as:
        service_principal_name: ${var.sp_a}
```

## 7. Deploy from your machine
```bash
cd pipelines
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
export BUNDLE_VAR_catalog=<catalog>
export BUNDLE_VAR_schema=<schema>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle run numbers
```
Why: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the pipeline, run starts an update and streams its events.

## 8. Deploy from GitHub with OAuth machine-to-machine
Workflow: `.github/workflows/pipelines-oauth-m2m.yml`. It runs on `workflow_dispatch` only, with `contents: read`, one deploy at a time, and always ends with destroy. Add the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`, and the repository variables (not secrets) `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA`, which feed `BUNDLE_VAR_catalog` and `BUNDLE_VAR_schema`. Setup of the service principal: [auth](../auth/README.md). The service principal needs `USE CATALOG` on the catalog and `USE SCHEMA`, `CREATE TABLE` and `CREATE MATERIALIZED VIEW` on the schema. It does not need `CREATE SCHEMA`.
Result (tested): the workflow ran validate, deploy, run and destroy, all four steps succeeded, the update ended `COMPLETED`, and destroy deleted the resources.

### Smallest tested scopes for this bundle
Tested in the [scope test](../experiments/scope-test/README.md) workflow, with an all-apis secret and these scopes in the profile.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `workspace,pipelines` | OK | OK | OK | OK |

`workspace` is needed first, because validate reads workspace files. `all-apis` works for every bundle and is the simple fallback. Profile setup is in [auth](../auth/README.md#scopes-for-bundle-deploys-tested).

## 9. Deploy from GitHub with workload identity federation
Databricks documents this as [OAuth token federation for GitHub Actions](https://docs.databricks.com/dev-tools/auth/provider-github): the CLI fetches a GitHub token and exchanges it for a Databricks token, so no Databricks secret is stored. A federation policy on the service principal must match the token's issuer, subject and audience. Workflow: `.github/workflows/pipelines-workload-identity.yml`, with `id-token: write` and `environment: dev`. Add the secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, and the repository variables `DATABRICKS_CATALOG` and `DATABRICKS_SCHEMA`; no client secret. The federated identity needs the same grants on the schema as above. The policy values, and the error you get without a matching policy, are in [auth](../auth/README.md#workload-identity-federation-github-actions-without-a-stored-secret).

## 10. Check it worked
`databricks bundle run numbers` prints the flow progress and ends with `Update <id> is COMPLETED.` Then query the table: `SELECT count(*) FROM <catalog>.<schema>.dab_pipelines_numbers` returns 5.

## 11. Update and destroy
Change the YAML or the SQL and deploy again; the plan shows `update`. Remove everything with:
```bash
databricks bundle destroy --auto-approve
```
Destroy deletes the pipeline and the uploaded files, and the tables when `cascade_on_destroy` is `true`. `bundle validate` leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` ([commands](../core/commands.md#validate-creates-a-folder)).

## 12. Errors we hit
- A new pipeline writes a table that a deleted pipeline still holds:
  ```
  Task pipeline failed with message: Workload failed, see run output for details.
  Update <id> has failed while trying to update table 'workspace.default.<table>'. Table `workspace`.`default`.`<table>` is already managed by pipeline <old-pipeline-id>. A table can be managed by only one pipeline at a time. If the pipeline was deleted recently, the table may still be associated with the original pipeline during the pipeline's restoration period.
  To manage the table from this pipeline and keep its data, move it to this pipeline by running `ALTER [MATERIALIZED VIEW | STREAMING TABLE] `workspace`.`default`.`<table>` SET TBLPROPERTIES('pipelines.pipelineId' = '<new-pipeline-id>')`, then start an update. See <docs-link> for requirements.
  Otherwise, use a different table name in this pipeline, or drop `workspace`.`default`.`<table>` if you no longer need its data.
  ```
  Fix: run the `ALTER` from the message with the new pipeline ID, or give each deploy its own schema or table name.
- An expectation with `ON VIOLATION FAIL UPDATE` stopped the update:
  ```
  Update <id> is FAILED since flow <catalog>.<schema>.strict_orders failed an expectation check.
  [EXPECTATION_VIOLATION.VERBOSITY_ALL] Flow '<catalog>.<schema>.strict_orders' failed to meet the expectation. Violated expectations: 'positive_amount'. Input data: '{}'. Output record: '{"id":2,"amount":-5.0}'. Missing input data: false
  ```
  Fix: correct the data, or relax the expectation to `EXPECT` or `ON VIOLATION DROP ROW`.
- `Error: no value assigned to required variable <name>`: set `catalog` and `schema` with `--var` or `BUNDLE_VAR_<name>`.
- A shell variable `BUNDLE_VAR_catalog` or `BUNDLE_VAR_schema` replaced the defaults: the first run wrote to another catalog and schema. Unset them or set them on purpose.
- `sync.exclude` patterns that match no file print `Warning: Pattern <name> does not match any files`. List only files that exist.

## 13. References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Pipeline tutorial for bundles](https://docs.databricks.com/dev-tools/bundles/pipelines-tutorial)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Lakeflow Spark Declarative Pipelines](https://docs.databricks.com/ldp/index)
- [Use Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog)
- [Move tables between pipelines](https://docs.databricks.com/ldp/move-table)
