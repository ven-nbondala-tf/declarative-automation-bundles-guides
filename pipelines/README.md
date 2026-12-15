# Pipelines: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

Part of the Declarative Automation Bundles guides (formerly Databricks Asset Bundles). Status labels: the [resources page](https://docs.databricks.com/dev-tools/bundles/resources) marks individual fields, for example "(Public Preview)" or "(Beta)" in a field description, and the generated table below carries those words from the schema. This guide does not add labels the page does not give.

## What it deploys
One serverless Lakeflow Spark Declarative Pipeline that builds a materialized view from a SQL file into `workspace.default`.

## Prerequisites
- Databricks CLI v1.31.0 signed in with `databricks auth login` (see [auth](../auth/README.md)).
- Permission to create the object in the workspace.

## Folder layout
- `databricks.yml`: the bundle.
- `src/numbers.sql`: `CREATE MATERIALIZED VIEW dab_pipelines_numbers`.
- `tested-fields.txt`: field paths tested on this CLI.

## databricks.yml explained
Open `databricks.yml` next to this text. `bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated tests never collide. The resource block under `resources.pipelines` is the object itself. `targets.dev` uses `mode: development`, which prefixes names (for most objects) with `[dev <your short name>]` and pauses schedules ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).

## Every field
Every field of the `pipelines` resource from the CLI schema. Fields marked "tested" were deployed and checked on CLI v1.31.0.

Notes for the fields people use most:
- `serverless: true`: the pipeline runs on serverless compute (tested).
- `catalog` and `schema`: where the pipeline publishes. A `BUNDLE_VAR_catalog` or `BUNDLE_VAR_schema` in your shell overrides the variable defaults, so the pipeline writes somewhere else (tested, see Errors).
- `libraries[].file.path`: the SQL or Python source file (tested).
- `cascade_on_destroy`: the destroy message says tables are deleted unless this is `false` (see Errors).

Every field the resource accepts is listed in [REFERENCE.md](REFERENCE.md).

## Permissions for this object
Pipeline levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_RUN`, `CAN_VIEW`, `IS_OWNER`.

```yaml
resources:
  pipelines:
    numbers:
      permissions:
        - group_name: <group-name>
          level: CAN_RUN
```

## Deploy from your machine
```bash
cd pipelines
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle summary
```
Why each step: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the object, summary prints its name and URL.

## Check it worked
Run `databricks bundle run numbers`. The update reaches `COMPLETED` and the flow `workspace.default.dab_pipelines_numbers` completes.

## Update and destroy
```bash
databricks bundle destroy --auto-approve
```
Destroy removes the deployed object and the uploaded files. `bundle validate` also leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` (see [commands](../core/commands.md)).

## Errors we hit
- Retaining the tables is documented: deleting a Unity Catalog pipeline in the default publishing mode keeps its materialized views, streaming tables and views, which stay queryable but stop updating until you move them into an active pipeline ([Use Unity Catalog with pipelines](https://docs.databricks.com/ldp/unity-catalog)). While the table is tied to the deleted pipeline, a new pipeline writing the same table fails. The fix is documented and tested: `ALTER MATERIALIZED VIEW <table> SET TBLPROPERTIES("pipelines.pipelineId"="<new-pipeline-id>")` ([Move tables between pipelines](https://docs.databricks.com/ldp/move-table)) succeeded once and the next run passed.
- The only mismatch is the CLI's destroy message. Tested on CLI 1.31.0 with a pipeline that built one materialized view:

  | `cascade_on_destroy` | Destroy message says | Table after destroy |
  |---|---|---|
  | `true` | the tables are deleted | gone |
  | field omitted | the tables are deleted, and suggests `cascade_on_destroy: false` to retain them | retained |
  | `false` | the tables "are retained, as 'cascade_on_destroy' is set to false" | retained |

  With the field omitted the message promises deletion and the tables stay. The schema description also says the field "Defaults to true (the server default)". To delete the tables with the pipeline, set `cascade_on_destroy: true`; to keep them on purpose, set `false`, so the message is accurate.
  A new pipeline that writes the same table then fails with:
  ```
  Task pipeline failed with message: Workload failed, see run output for details.
  Update <id> has failed while trying to update table 'workspace.default.<table>'. Table `workspace`.`default`.`<table>` is already managed by pipeline <old-pipeline-id>. A table can be managed by only one pipeline at a time. If the pipeline was deleted recently, the table may still be associated with the original pipeline during the pipeline's restoration period.
To manage the table from this pipeline and keep its data, move it to this pipeline by running `ALTER [MATERIALIZED VIEW | STREAMING TABLE] `workspace`.`default`.`<table>` SET TBLPROPERTIES('pipelines.pipelineId' = '<new-pipeline-id>')`, then start an update. See <docs-link> for requirements.
Otherwise, use a different table name in this pipeline, or drop `workspace`.`default`.`<table>` if you no longer need its data.
  ```
  Fix: run the `ALTER` from the message with the new pipeline ID, or give each deploy its own schema or table name.
- A shell variable `BUNDLE_VAR_catalog` or `BUNDLE_VAR_schema` replaced the defaults: the first run wrote to another catalog and schema. Unset them or set them on purpose.

## References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
