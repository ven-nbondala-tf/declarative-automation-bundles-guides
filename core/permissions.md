# Permissions

Tested with Databricks CLI 1.31.0.

 Source: [bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions) (last updated Nov 17, 2026 on the page).

## Status of the tests
The four checks below need groups created through the **account** SCIM endpoint. The login available for this guide is a workspace U2M profile. `databricks account groups list` returned `Error: Not Found` with it, so account groups could not be created. No permission test was run. Everything below is from the docs and is marked **not tested**.

## 1. Top-level permissions
- A top-level `permissions` mapping applies to all supported resources in the bundle. Allowed levels: `CAN_VIEW`, `CAN_MANAGE`, `CAN_RUN`. The page recommends this approach.
- Each entry names `user_name`, `group_name` or `service_principal_name`.
- How a top-level level maps to each resource type is not tabled on the page. Not tested.

## 2. Per-resource permissions
Levels per resource, from the page:
- Alerts: CAN_EDIT, CAN_MANAGE, CAN_READ, CAN_RUN
- Apps: CAN_MANAGE, CAN_USE
- Clusters: CAN_ATTACH_TO, CAN_MANAGE, CAN_RESTART
- Dashboards: CAN_EDIT, CAN_MANAGE, CAN_RUN, CAN_READ*
- Jobs: CAN_MANAGE, CAN_MANAGE_RUN, CAN_VIEW, IS_OWNER
- Pipelines: CAN_MANAGE, CAN_RUN, CAN_VIEW, IS_OWNER
- SQL warehouse: CAN_MANAGE, CAN_USE, CAN_VIEW, CAN_MONITOR, IS_OWNER

Precedence, from the page: a resource-level entry for a principal overrides the top-level entry for that principal on that resource. Entries at the same level combine to the highest level. Resource permissions in the top-level `resources` mapping and in a target combine.

## 3. Unity Catalog grants
Grants on schemas, volumes and catalogs use a `grants` list with `principal` and `privileges`. Not covered in phase A and not tested.

## 4. run_as and ownership
In production mode the docs expect `run_as` and `permissions`. Not tested. In the jobs examples, a `prod` target with `mode: production`, `run_as` and `permissions` deployed and was destroyed (tested). Validating production mode without `workspace.root_path` returned a recommendation to set it (tested).

## Plan to finish the tests
Run them with an account-level login that can create groups, using random suffixes and removing the groups in the same step. Check each result with the permissions API.
