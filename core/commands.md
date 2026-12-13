# Commands and what they change in the workspace

Tested with Databricks CLI 1.31.0.

 Source for the command list: [bundle command reference](https://docs.databricks.com/dev-tools/cli/bundle-commands). Observations below come from the tests in `_local` logs of the jobs, pipelines, dashboards and apps projects.

| Command | Creates or changes in the workspace | Tested |
|---|---|---|
| `bundle validate` | Creates an empty folder `/Workspace/Users/<you>/.bundle/<bundle-name>`. Creates no resource. | tested on CLI 1.31.0 |
| `bundle plan` | Nothing. Prints `create`, `update` or `delete` per resource. | tested on CLI 1.31.0 |
| `bundle deploy` | Uploads files to `.../.bundle/<name>/<target>/files` and creates or updates resources. | tested on CLI 1.31.0 |
| `bundle summary` | Nothing. Prints names and URLs. An app shows `URL: (not deployed)` until it runs. | tested on CLI 1.31.0 |
| `bundle run <key>` | Starts a job run, a pipeline update or an app. A job run creates a run record. | tested on CLI 1.31.0 |
| `bundle destroy` | Deletes the resources and the files folder. | tested on CLI 1.31.0 |
| `bundle init`, `generate`, `deployment bind` | Not covered in this phase. | not tested |

## Validate creates a folder
The command reference describes validate as a check that configuration files are syntactically correct. The example output shows a workspace path. We saw `bundle validate` create an empty folder at that path in the workspace on CLI v1.31.0, for every bundle we validated. The docs and the CLI release notes we searched do not mention it. Delete it with `databricks workspace delete --recursive <path>` if you only validated. An open user report asks for an offline validate: [databricks/cli issue 8634](https://github.com/databricks/cli/issues/8634).

## Destroy and pipeline tables
Destroy printed that it would delete a pipeline "along with the Streaming Tables (STs) and Materialized Views (MVs) managed by them". The pipeline was removed, but the materialized view stayed in the catalog and was not soft-deleted. The message and the behavior disagree.

Destroy keeps the tables tied to the deleted pipeline during its restoration period; a new pipeline writing the same table fails until then. The docs say that deleting a Unity Catalog pipeline in the default publishing mode retains its materialized views, streaming tables and views, which stay queryable but stop updating until you move them into an active pipeline ([Use Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog), [release notes](https://docs.databricks.com/release-notes/dlt/2026)). The docs give no length for the restoration period. Documented ways to release the table: run `ALTER MATERIALIZED VIEW <table> SET TBLPROPERTIES("pipelines.pipelineId"="<new-pipeline-id>")` ([Move tables between pipelines](https://docs.databricks.com/ldp/move-table)), or drop the table. The `ALTER` was tested once: it succeeded and the new pipeline then updated the table, `TERMINATED SUCCESS`.

Error text and fix: see [pipelines](../pipelines/README.md#errors-we-hit).

## Disagreement: which login the CLI uses
An environment variable `DATABRICKS_TOKEN` with `DATABRICKS_HOST` takes the place of a profile: `databricks auth describe` reported `Authenticated with: pat` although a U2M profile existed. Our first test run used the token by accident. We reran every test with `DATABRICKS_CONFIG_PROFILE=genie` and the token unset, and `auth describe` then reported `databricks-cli`. See [variables](variables-and-targets.md).
