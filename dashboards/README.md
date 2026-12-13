# Dashboards: Declarative Automation Bundles

Part of the Declarative Automation Bundles guides (formerly Databricks Asset Bundles). CLI version tested: v1.31.0. Workspace: Databricks on AWS, serverless compute. Status labels: the [resources page](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) marks individual fields, for example "(Public Preview)" or "(Beta)" in a field description, and the generated table below carries those words from the schema. This guide does not add labels the page does not give.

## What it deploys
One AI/BI dashboard with a dataset and a table widget, created from a `.lvdash.json` file and bound to the serverless starter warehouse.

## Prerequisites
- Databricks CLI v1.31.0 signed in with `databricks auth login` (see [auth/u2m](../auth/u2m/README.md)).
- Permission to create the object in the workspace.

## Folder layout
- `databricks.yml`: the bundle.
- `src/overview.lvdash.json`: dataset and page definition.
- `tested-fields.txt`: field paths tested on this CLI.

## databricks.yml explained
Open `databricks.yml` next to this text. `bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated tests never collide. The resource block under `resources.dashboards` is the object itself. `targets.dev` uses `mode: development`, which prefixes names (for most objects) with `[dev <your short name>]` and pauses schedules ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).

## Every field
Every field of the `dashboards` resource from the CLI schema. Fields marked "tested" were deployed and checked on CLI v1.31.0.

Notes for the fields people use most:
- `display_name`: shown in the workspace; development mode adds the `[dev <short name>]` prefix (tested).
- `file_path`: a `.lvdash.json` file exported from a dashboard (tested).
- `warehouse_id`: the SQL warehouse the dashboard runs on. We look it up by name with a variable `lookup` (tested).

<!-- generated-start:dashboards -->
Generated from `databricks bundle schema`, CLI v1.31.0. Do not edit between the markers.

| Field path | Type | Required | Tested | Description |
|---|---|---|---|---|
| `create_time` | string | no | not tested | The timestamp of when the dashboard was created. |
| `dashboard_id` | string | no | not tested | UUID identifying the dashboard. |
| `dataset_catalog` | string | no | not tested | Sets the default catalog for all datasets in this dashboard. When set, this overrides the catalog specified in individual dataset definitions. |
| `dataset_schema` | string | no | not tested | Sets the default schema for all datasets in this dashboard. When set, this overrides the schema specified in individual dataset definitions. |
| `display_name` | string | no | tested on CLI 1.31.0 | The display name of the dashboard. |
| `embed_credentials` | boolean | no | not tested |  |
| `etag` | string | no | not tested | The etag for the dashboard. Can be optionally provided on updates to ensure that the dashboard has not been modified since the last read. This field is excluded in List Dashboards responses. |
| `file_path` | string | no | tested on CLI 1.31.0 |  |
| `lifecycle` | object | no | not tested | Settings that control the deployment lifecycle of the resource, such as preventing it from being destroyed. |
| `lifecycle.depends_on` | array of object | no | not tested | Resources that must be deployed before this resource and deleted after it. Unlike variable references, this only affects ordering. |
| `lifecycle.depends_on[].resource` | string | yes | not tested | Key of the resource to depend on, as `foo` or `jobs.foo`, or of its grants or permissions, as `schemas.foo.grants`. |
| `lifecycle.prevent_destroy` | boolean | no | not tested | Lifecycle setting to prevent the resource from being destroyed. |
| `lifecycle_state` | enum: ACTIVE, TRASHED | no | not tested | The state of the dashboard resource. Used for tracking trashed status. |
| `parent_path` | string | no | not tested | The workspace path of the folder containing the dashboard. Includes leading slash and no trailing slash. This field is excluded in List Dashboards responses. |
| `path` | string | no | not tested | The workspace path of the dashboard asset, including the file name. Exported dashboards always have the file extension `.lvdash.json`. This field is excluded in List Dashboards responses. |
| `permissions` | array of object | no | not tested | The permissions to apply to this resource. |
| `permissions[].group_name` | string | no | not tested | The name of the group granted the permission level. |
| `permissions[].level` | enum: CAN_MANAGE, CAN_RESTART, CAN_ATTACH_TO, IS_OWNER, CAN_MANAGE_RUN, CAN_VIEW, CAN_READ, CAN_RUN, CAN_EDIT, CAN_USE, CAN_MANAGE_STAGING_VERSIONS, CAN_MANAGE_PRODUCTION_VERSIONS, CAN_EDIT_METADATA, CAN_VIEW_METADATA, CAN_BIND, CAN_QUERY, CAN_MONITOR, CAN_CREATE, CAN_MONITOR_ONLY, CAN_CREATE_APP | yes | not tested | The permission level to apply. The allowed levels depend on the resource type. |
| `permissions[].service_principal_name` | string | no | not tested | The name of the service principal granted the permission level. |
| `permissions[].user_name` | string | no | not tested | The name of the user granted the permission level. |
| `serialized_dashboard` | object | no | not tested | The contents of the dashboard in serialized string form. This field is excluded in List Dashboards responses. Use the [get dashboard API](https://docs.databricks.com/api/workspace/lakeview/get) to retrieve an example response, which includes the `serialized_dashboard` field. This field provides the structure of the JSON string that represents the dashboard's layout and components. |
| `update_time` | string | no | not tested | The timestamp of when the dashboard was last updated by the user. This field is excluded in List Dashboards responses. |
| `warehouse_id` | string | no | tested on CLI 1.31.0 | The warehouse ID used to run the dashboard. |
<!-- generated-end:dashboards -->

## Permissions for this object
Dashboard levels from the [permissions page](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions): `CAN_EDIT`, `CAN_MANAGE`, `CAN_RUN`, `CAN_READ*` (the asterisk is on the docs page). Not tested yet (see [permissions](../core/permissions.md)).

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

## Deploy from GitHub
OAuth M2M and workload identity federation setups are in [auth/](../auth/README.md). A workflow for this object is not part of this release of the guide.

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
- [Declarative Automation Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
