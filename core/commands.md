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

## Validate creates a folder
The command reference describes validate as a check that configuration files are syntactically correct. The example output shows a workspace path. We saw `bundle validate` create an empty folder at that path in the workspace on CLI v1.31.0, for every bundle we validated. The docs and the CLI release notes we searched do not mention it. Delete it with `databricks workspace delete --recursive <path>` if you only validated. An open user report asks for an offline validate: [databricks/cli issue 8634](https://github.com/databricks/cli/issues/8634).

## Destroy and pipeline tables
Retaining the tables is documented ([Use Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog)): deleting a Unity Catalog pipeline keeps its tables, and a new pipeline writing the same table fails until you release it with `ALTER ... SET TBLPROPERTIES("pipelines.pipelineId"=...)` ([Move tables between pipelines](https://docs.databricks.com/ldp/move-table), tested).

The only mismatch is the CLI's destroy message. With `cascade_on_destroy` omitted, destroy printed that it would delete the tables along with the pipeline, and the tables stayed. With `cascade_on_destroy: true` they were deleted; with `false` the message said they are retained and they were. Table and details: [pipelines](../pipelines/README.md#10-errors-we-hit).

## Disagreement: which login the CLI uses
An environment variable `DATABRICKS_TOKEN` with `DATABRICKS_HOST` takes the place of a profile: `databricks auth describe` reported `Authenticated with: pat` although a U2M profile existed. Our first test run used the token by accident. We reran every test with `DATABRICKS_CONFIG_PROFILE=genie` and the token unset, and `auth describe` then reported `databricks-cli`. See [variables](variables-and-targets.md).
