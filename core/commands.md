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
Destroy said it would delete a pipeline "along with the Streaming Tables (STs) and Materialized Views (MVs) managed by them". The pipeline and its event log were removed, but the materialized view was still in the catalog 1, 5 and 15 minutes later and was not soft-deleted (see [pipelines](../pipelines/README.md)). The message and the behavior disagree. A new pipeline creating the same table then fails because the table is still associated with the deleted pipeline during its "restoration period" (error text in the pipelines README). Also, `bundle deploy` uploads the whole bundle folder, README included.

## Disagreement: which login the CLI uses
An environment variable `DATABRICKS_TOKEN` with `DATABRICKS_HOST` takes the place of a profile: `databricks auth describe` reported `Authenticated with: pat` although a U2M profile existed. Our first test run used the token by accident. We reran every test with `DATABRICKS_CONFIG_PROFILE=genie` and the token unset, and `auth describe` then reported `databricks-cli`. See [variables](variables-and-targets.md).
