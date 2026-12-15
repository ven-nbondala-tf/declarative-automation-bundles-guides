# Dashboards: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

Part of the Declarative Automation Bundles guides (formerly Databricks Asset Bundles). Status labels: the [resources page](https://docs.databricks.com/dev-tools/bundles/resources) marks individual fields, for example "(Public Preview)" or "(Beta)" in a field description, and the generated table below carries those words from the schema. This guide does not add labels the page does not give.

## What it deploys
One AI/BI dashboard with a dataset and a table widget, created from a `.lvdash.json` file and bound to the serverless starter warehouse.

## Prerequisites
- Databricks CLI v1.31.0 signed in with `databricks auth login` (see [auth](../auth/README.md)).
- Permission to create the object in the workspace.

## Folder layout
- `databricks.yml`: the bundle.
- `src/overview.lvdash.json`: dataset and page definition.
- `tested-fields.txt`: field paths tested on this CLI.

## databricks.yml explained
Open `databricks.yml` next to this text. `bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated tests never collide. The resource block under `resources.dashboards` is the object itself. `targets.dev` uses `mode: development`, which prefixes names (for most objects) with `[dev <your short name>]` and pauses schedules ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).

## Every field
Every field of the `dashboards` resource from the CLI schema. Fields marked "tested" were deployed and checked on CLI v1.31.0.

Notes for the fields people use most:
- `display_name`: shown in the workspace; development mode adds the `[dev <short name>]` prefix (tested).
- `file_path`: a `.lvdash.json` file exported from a dashboard (tested).
- `warehouse_id`: the SQL warehouse the dashboard runs on. We look it up by name with a variable `lookup` (tested).

Every field the resource accepts is listed in [REFERENCE.md](REFERENCE.md).

## Permissions for this object
Dashboard levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_EDIT`, `CAN_MANAGE`, `CAN_RUN`, `CAN_READ*` (the asterisk is on the docs page).

## Deploy from your machine
```bash
cd dashboards
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle summary
```
Why each step: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the object, summary prints its name and URL.

## Check it worked
Deploy created `dashboards.overview` and `bundle summary` printed its name and URL. We did not open or publish the dashboard in the UI in this test.

## Update and destroy
```bash
databricks bundle destroy --auto-approve
```
Destroy removes the deployed object and the uploaded files. `bundle validate` also leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` (see [commands](../core/commands.md)).

## Errors we hit
None in the tested run.

## References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
