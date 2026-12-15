# Dashboards: field reference

Tested with Databricks CLI 1.31.0.

Every field the `dashboards` resource accepts, generated from `databricks bundle schema`. Stage is the value the schema gives. The readable guide is [README.md](README.md).

## Every field

<!-- generated-start:dashboards -->
Generated from `databricks bundle schema`, CLI v1.31.0. Do not edit between the markers.

| Field path | Type | Required | Stage | Tested | Description |
|---|---|---|---|---|---|
| `create_time` | string | no |  |  | The timestamp of when the dashboard was created. |
| `dashboard_id` | string | no |  |  | UUID identifying the dashboard. |
| `dataset_catalog` | string | no |  | yes | Sets the default catalog for all datasets in this dashboard. When set, this overrides the catalog specified in individual dataset definitions. |
| `dataset_schema` | string | no |  | yes | Sets the default schema for all datasets in this dashboard. When set, this overrides the schema specified in individual dataset definitions. |
| `display_name` | string | no |  | yes | The display name of the dashboard. |
| `embed_credentials` | boolean | no |  | yes |  |
| `etag` | string | no |  |  | The etag for the dashboard. Can be optionally provided on updates to ensure that the dashboard has not been modified since the last read. This field is excluded in List Dashboards responses. |
| `file_path` | string | no |  | yes |  |
| `lifecycle` | object | no |  | yes | Settings that control the deployment lifecycle of the resource, such as preventing it from being destroyed. |
| `lifecycle.depends_on` | array of object | no |  |  | Resources that must be deployed before this resource and deleted after it. Unlike variable references, this only affects ordering. |
| `lifecycle.depends_on[].resource` | string | yes |  |  | Key of the resource to depend on, as `foo` or `jobs.foo`, or of its grants or permissions, as `schemas.foo.grants`. |
| `lifecycle.prevent_destroy` | boolean | no |  | yes | Lifecycle setting to prevent the resource from being destroyed. |
| `lifecycle_state` | enum: ACTIVE, TRASHED | no |  |  | The state of the dashboard resource. Used for tracking trashed status. |
| `parent_path` | string | no |  | yes | The workspace path of the folder containing the dashboard. Includes leading slash and no trailing slash. This field is excluded in List Dashboards responses. |
| `path` | string | no |  |  | The workspace path of the dashboard asset, including the file name. Exported dashboards always have the file extension `.lvdash.json`. This field is excluded in List Dashboards responses. |
| `permissions` | array of object | no |  | yes | The permissions to apply to this resource. |
| `permissions[].group_name` | string | no |  |  | The name of the group granted the permission level. |
| `permissions[].level` | enum: CAN_MANAGE, CAN_RESTART, CAN_ATTACH_TO, IS_OWNER, CAN_MANAGE_RUN, CAN_VIEW, CAN_READ, CAN_RUN, CAN_EDIT, CAN_USE, CAN_MANAGE_STAGING_VERSIONS, CAN_MANAGE_PRODUCTION_VERSIONS, CAN_EDIT_METADATA, CAN_VIEW_METADATA, CAN_BIND, CAN_QUERY, CAN_MONITOR, CAN_CREATE, CAN_MONITOR_ONLY, CAN_CREATE_APP | yes |  | yes | The permission level to apply. The allowed levels depend on the resource type. |
| `permissions[].service_principal_name` | string | no |  | yes | The name of the service principal granted the permission level. |
| `permissions[].user_name` | string | no |  |  | The name of the user granted the permission level. |
| `serialized_dashboard` | object | no |  | yes | The contents of the dashboard in serialized string form. This field is excluded in List Dashboards responses. Use the [get dashboard API](https://docs.databricks.com/api/workspace/lakeview/get) to retrieve an example response, which includes the `serialized_dashboard` field. This field provides the structure of the JSON string that represents the dashboard's layout and components. |
| `update_time` | string | no |  |  | The timestamp of when the dashboard was last updated by the user. This field is excluded in List Dashboards responses. |
| `warehouse_id` | string | no |  | yes | The warehouse ID used to run the dashboard. |
<!-- generated-end:dashboards -->
