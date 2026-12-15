# Apps: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

Part of the Declarative Automation Bundles guides (formerly Databricks Asset Bundles). Status labels: the [resources page](https://docs.databricks.com/dev-tools/bundles/resources) marks individual fields, for example "(Public Preview)" or "(Beta)" in a field description, and the generated table below carries those words from the schema. This guide does not add labels the page does not give.

## What it deploys
One small Python app that answers every request with one line, started with `bundle run`.

## Prerequisites
- Databricks CLI v1.31.0 signed in with `databricks auth login` (see [auth](../auth/README.md)).
- Permission to create the object in the workspace.

## Folder layout
- `databricks.yml`: the bundle.
- `src/app.py` and `src/app.yaml`: the app and its start command.
- `tested-fields.txt`: field paths tested on this CLI.

## databricks.yml explained
Open `databricks.yml` next to this text. `bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated tests never collide. The resource block under `resources.apps` is the object itself. `targets.dev` uses `mode: development`, which prefixes names (for most objects) with `[dev <your short name>]` and pauses schedules ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).

## Every field
Every field of the `apps` resource from the CLI schema. Fields marked "tested" were deployed and checked on CLI v1.31.0.

Notes for the fields people use most:
- `name`: the deployed app was named `dab-apps-<suffix>`, without the `[dev <short name>]` prefix (tested). The [deployment modes page](https://docs.databricks.com/dev-tools/bundles/deployment-modes) says development mode prepends the prefix to "all resources that are not deployed as files or notebooks", which would include apps. The page does not explain why apps differ, so the docs and the test disagree.
- `source_code_path`: the folder that holds `app.yaml` and the code (tested).
- `description`: free text (tested).

Every field the resource accepts is listed in [REFERENCE.md](REFERENCE.md).

## Permissions for this object
App levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_USE`.

## Deploy from your machine
```bash
cd apps
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle summary
```
Why each step: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the object, summary prints its name and URL.

## Check it worked
`databricks bundle run hello` started the app: "App started successfully" and printed its URL. Deploy alone creates the app but does not start it: `bundle summary` showed `URL: (not deployed)` before the run.

## Update and destroy
```bash
databricks bundle destroy --auto-approve
```
Destroy removes the deployed object and the uploaded files. `bundle validate` also leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` (see [commands](../core/commands.md)).

## Errors we hit
None in the tested run. This workspace already holds one app, and a second app deployed and ran fine, so the app limit was not hit here.

## References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
