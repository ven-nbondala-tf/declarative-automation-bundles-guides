# Apps: field reference

Tested with Databricks CLI 1.31.0.

Every field the `apps` resource accepts, generated from `databricks bundle schema`. Stage is the value the schema gives. The readable guide is [README.md](README.md).

## Every field

<!-- generated-start:apps -->
Generated from `databricks bundle schema`, CLI v1.31.0. Do not edit between the markers.

| Field path | Type | Required | Stage | Tested | Description |
|---|---|---|---|---|---|
| `budget_policy_id` | string | no | PUBLIC_PREVIEW |  | [Public Preview] ID of the serverless budget policy that the app's compute usage is attributed to. Budget policies and usage policies are alternatives: set at most one of `budget_policy_id` and `usage_policy_id`. |
| `compute_max_instances` | integer | no | GA |  | Maximum number of app instances the app is configured to run. Must be set together with `compute_min_instances`. |
| `compute_min_instances` | integer | no | GA |  | Minimum number of app instances the app is configured to run. Must be set together with `compute_max_instances`. |
| `compute_size` | enum: MEDIUM, LARGE, XLARGE | no | GA | yes | Size of the compute instances the app runs on. Defaults to MEDIUM. Larger sizes provide more CPU and memory at a higher hourly cost. Leave unset for an app in a space: apps in a space always run on space compute and reject any other size. See https://docs.databricks.com/dev-tools/databricks-apps/compute-size. |
| `config` | object | no |  | yes |  |
| `config.command` | array of string | no |  | yes |  |
| `config.env` | array of object | no |  | yes |  |
| `config.env[].name` | string | yes |  | yes |  |
| `config.env[].value` | string | no |  | yes |  |
| `config.env[].value_from` | string | no |  | yes |  |
| `description` | string | no | GA | yes | The description of the app. |
| `forward_user_access_token` | boolean | no | PRIVATE_PREVIEW |  | [Private Preview] Forward the user's access token to the app. Requires stopping and starting app compute to take effect. |
| `git_repository` | object | no | GA | yes | Git repository configuration for app deployments. When specified, deployments can reference code from this repository by providing only the git reference (branch, tag, or commit). |
| `git_repository.auto_deploy` | boolean | no | GA |  | When true, automatically deploys the app on push events to the branch configured in the app's deployment_source.git_source. |
| `git_repository.caller_credential_id` | integer | no | GA |  | ID of a personal access token Git credential owned by the caller, used to grant the app's service principal access to this repository. |
| `git_repository.provider` | string | yes | GA | yes | Git provider. Case insensitive. Supported values: gitHub, gitHubEnterprise, bitbucketCloud, bitbucketServer, azureDevOpsServices, gitLab, gitLabEnterpriseEdition, awsCodeCommit. |
| `git_repository.url` | string | yes | GA | yes | URL of the Git repository. |
| `git_source` | object | no | GA | yes | Git source configuration for app deployments. Specifies which git reference (branch, tag, or commit) to use when deploying the app. Used in conjunction with git_repository to deploy code directly from git. The source_code_path within git_source specifies the relative path to the app code within the repository. |
| `git_source.branch` | string | no | GA | yes | Git branch to checkout. |
| `git_source.commit` | string | no | GA |  | Git commit SHA to checkout. |
| `git_source.source_code_path` | string | no | GA | yes | Relative path to the app source code within the Git repository. If not specified, the root of the repository is used. |
| `git_source.tag` | string | no | GA |  | Git tag to checkout. |
| `lifecycle` | object | no |  | yes | Settings that control the deployment lifecycle of the resource, such as preventing it from being destroyed. |
| `lifecycle.depends_on` | array of object | no |  |  | Resources that must be deployed before this resource and deleted after it. Unlike variable references, this only affects ordering. |
| `lifecycle.depends_on[].resource` | string | yes |  |  | Key of the resource to depend on, as `foo` or `jobs.foo`, or of its grants or permissions, as `schemas.foo.grants`. |
| `lifecycle.prevent_destroy` | boolean | no |  |  | Lifecycle setting to prevent the resource from being destroyed. |
| `lifecycle.started` | boolean | no |  | yes | Lifecycle setting to deploy the resource in started mode. Only supported for apps, clusters, and sql_warehouses. |
| `name` | string | yes | GA | yes | The name of the app. The name must contain only lowercase alphanumeric characters and hyphens. It must be unique within the workspace. |
| `permissions` | array of object | no |  | yes | The permissions to apply to this resource. |
| `permissions[].group_name` | string | no |  |  | The name of the group granted the permission level. |
| `permissions[].level` | enum: CAN_MANAGE, CAN_USE | yes |  | yes | The permission level to apply. The allowed levels depend on the resource type. |
| `permissions[].service_principal_name` | string | no |  | yes | The name of the service principal granted the permission level. |
| `permissions[].user_name` | string | no |  |  | The name of the user granted the permission level. |
| `resources` | array of object | no | GA | yes | Databricks resources the app depends on. Each entry grants the app's service principal the listed permission on one resource and makes that resource available to the app under the entry's name. |
| `resources[].app` | object | no | GA |  | Another app in the workspace that this app is granted access to. |
| `resources[].app.name` | string | no | GA |  | Name of the app to grant access to. |
| `resources[].app.permission` | enum: CAN_USE | no | GA |  | Permission to grant on that app. |
| `resources[].database` | object | no | GA |  | Lakebase Provisioned database the app is granted access to. |
| `resources[].database.database_name` | string | yes | GA |  | Name of the database within the instance. |
| `resources[].database.instance_name` | string | yes | GA |  | Name of the Lakebase database instance. |
| `resources[].database.permission` | enum: CAN_CONNECT_AND_CREATE | yes | GA |  | Permission to grant the app on the database. |
| `resources[].description` | string | no | GA |  | Description of the App Resource. |
| `resources[].experiment` | object | no | GA |  | MLflow experiment the app is granted access to. |
| `resources[].experiment.experiment_id` | string | yes | GA |  | ID of the MLflow experiment. |
| `resources[].experiment.permission` | enum: CAN_MANAGE, CAN_EDIT, CAN_READ | yes | GA |  | Permission to grant the app on the experiment. |
| `resources[].genie_space` | object | no | GA |  | Genie space the app is granted access to. |
| `resources[].genie_space.name` | string | yes | GA |  |  |
| `resources[].genie_space.permission` | enum: CAN_MANAGE, CAN_EDIT, CAN_RUN, CAN_VIEW | yes | GA |  | Permission to grant the app on the Genie space. |
| `resources[].genie_space.space_id` | string | yes | GA |  | ID of the Genie space. |
| `resources[].job` | object | no | GA |  | Lakeflow job the app is granted access to. |
| `resources[].job.id` | string | yes | GA |  | Id of the job to grant permission on. |
| `resources[].job.permission` | enum: CAN_MANAGE, IS_OWNER, CAN_MANAGE_RUN, CAN_VIEW | yes | GA |  | Permissions to grant on the Job. Supported permissions are: "CAN_MANAGE", "IS_OWNER", "CAN_MANAGE_RUN", "CAN_VIEW". |
| `resources[].name` | string | yes | GA | yes | Key that identifies the resource within the app. The app configuration (app.yaml) references the resource by this key. |
| `resources[].postgres` | object | no | GA |  | Lakebase Autoscaling Postgres database the app is granted access to. |
| `resources[].postgres.branch` | string | no | GA |  | Resource name of the Lakebase Autoscaling branch, in the form `projects/{project}/branches/{branch}`. |
| `resources[].postgres.database` | string | no | GA |  | Resource name of the database within the branch, in the form `projects/{project}/branches/{branch}/databases/{database}`. |
| `resources[].postgres.permission` | enum: CAN_CONNECT_AND_CREATE | no | GA |  | Permission to grant the app on the database. |
| `resources[].secret` | object | no | GA |  | Secret the app is granted access to. |
| `resources[].secret.key` | string | yes | GA |  | Key of the secret to grant permission on. |
| `resources[].secret.permission` | enum: READ, WRITE, MANAGE | yes | GA |  | Permission to grant on the secret scope. For secrets, only one permission is allowed. Permission must be one of: "READ", "WRITE", "MANAGE". |
| `resources[].secret.scope` | string | yes | GA |  | Scope of the secret to grant permission on. |
| `resources[].serving_endpoint` | object | no | GA |  | Model serving endpoint the app is granted access to. |
| `resources[].serving_endpoint.name` | string | yes | GA |  | Name of the serving endpoint to grant permission on. |
| `resources[].serving_endpoint.permission` | enum: CAN_MANAGE, CAN_QUERY, CAN_VIEW | yes | GA |  | Permission to grant on the serving endpoint. Supported permissions are: "CAN_MANAGE", "CAN_QUERY", "CAN_VIEW". |
| `resources[].sql_warehouse` | object | no | GA | yes | SQL warehouse the app is granted access to. |
| `resources[].sql_warehouse.id` | string | yes | GA | yes | Id of the SQL warehouse to grant permission on. |
| `resources[].sql_warehouse.permission` | enum: CAN_MANAGE, CAN_USE, IS_OWNER | yes | GA | yes | Permission to grant on the SQL warehouse. Supported permissions are: "CAN_MANAGE", "CAN_USE", "IS_OWNER". |
| `resources[].uc_securable` | object | no | GA | yes | Unity Catalog securable (volume, table, function, connection or model service) the app is granted a privilege on. |
| `resources[].uc_securable.permission` | enum: READ_VOLUME, WRITE_VOLUME, SELECT, EXECUTE, USE_CONNECTION, MODIFY | yes | GA | yes | Privilege to grant the app on the securable. The privilege must be valid for the securable type, such as READ_VOLUME for a volume or SELECT for a table. |
| `resources[].uc_securable.securable_full_name` | string | yes | GA | yes | Full name of the Unity Catalog securable. For volumes, tables and functions this is the three-level catalog.schema.object name. |
| `resources[].uc_securable.securable_type` | enum: VOLUME, TABLE, FUNCTION, CONNECTION, MODEL_SERVICE | yes | GA | yes | Kind of Unity Catalog securable that `securable_full_name` refers to. |
| `source_code_path` | string | no | GA | yes | Workspace file system path of the app source code. On create, the app is deployed from this path. Alternative to `git_source`. |
| `space` | string | no | PUBLIC_BETA |  | [Beta] Name of the space this app belongs to. |
| `telemetry_export_destinations` | array of object | no | GA |  | Destinations that receive the app's OpenTelemetry logs, metrics and traces. Changes take effect when the app is next deployed. |
| `telemetry_export_destinations[].unity_catalog` | object | no | GA |  | Unity Catalog tables that receive the telemetry. |
| `telemetry_export_destinations[].unity_catalog.logs_table` | string | yes | GA |  | Three-level name of the Unity Catalog table that receives OpenTelemetry logs. The table is created if it does not exist. |
| `telemetry_export_destinations[].unity_catalog.metrics_table` | string | yes | GA |  | Three-level name of the Unity Catalog table that receives OpenTelemetry metrics. The table is created if it does not exist. |
| `telemetry_export_destinations[].unity_catalog.traces_table` | string | yes | GA |  | Three-level name of the Unity Catalog table that receives OpenTelemetry traces (spans). The table is created if it does not exist. |
| `thumbnail_path` | string | no |  | yes | The local path of a PNG or JPEG image of at most 250 KB to show as the app's thumbnail in the Apps UI, relative to the defining YAML file. Removing it deletes the thumbnail. |
| `usage_policy_id` | string | no | PUBLIC_PREVIEW |  | [Public Preview] ID of the usage policy that the app's compute usage is attributed to. Alternative to `budget_policy_id`. |
| `user_api_scopes` | array of string | no | PUBLIC_PREVIEW | yes | [Public Preview] API scopes the app requests for user authorization. The user access token that Databricks forwards to the app is limited to these scopes plus the default identity scopes, so the app can act on the user's behalf only within them. Workspace admins can restrict which scopes apps in the workspace may request. See https://docs.databricks.com/dev-tools/databricks-apps/auth. |
<!-- generated-end:apps -->
