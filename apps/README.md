# Apps: Declarative Automation Bundles

Part of the Declarative Automation Bundles guides (formerly Databricks Asset Bundles). CLI version tested: v1.31.0. Workspace: Databricks on AWS, serverless compute. Status labels: the [resources page](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) marks individual fields, for example "(Public Preview)" or "(Beta)" in a field description, and the generated table below carries those words from the schema. This guide does not add labels the page does not give.

## What it deploys
One small Python app that answers every request with one line, started with `bundle run`.

## Prerequisites
- Databricks CLI v1.31.0 signed in with `databricks auth login` (see [auth/u2m](../auth/u2m/README.md)).
- Permission to create the object in the workspace.

## Folder layout
- `databricks.yml`: the bundle.
- `src/app.py` and `src/app.yaml`: the app and its start command.
- `tested-fields.txt`: field paths tested on this CLI.

## databricks.yml explained
Open `databricks.yml` next to this text. `bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated tests never collide. The resource block under `resources.apps` is the object itself. `targets.dev` uses `mode: development`, which prefixes names (for most objects) with `[dev <your short name>]` and pauses schedules ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).

## Every field
Every field of the `apps` resource from the CLI schema. Fields marked "tested" were deployed and checked on CLI v1.31.0.

Notes for the fields people use most:
- `name`: the deployed app was named `dab-apps-<suffix>`, without the `[dev <short name>]` prefix (tested). The [deployment modes page](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) says development mode prepends the prefix to "all resources that are not deployed as files or notebooks", which would include apps. The page does not explain why apps differ, so the docs and the test disagree.
- `source_code_path`: the folder that holds `app.yaml` and the code (tested).
- `description`: free text (tested).

<!-- generated-start:apps -->
Generated from `databricks bundle schema`, CLI v1.31.0. Do not edit between the markers.

| Field path | Type | Required | Tested | Description |
|---|---|---|---|---|
| `budget_policy_id` | string | no | not tested | [Public Preview] ID of the serverless budget policy that the app's compute usage is attributed to. Budget policies and usage policies are alternatives: set at most one of `budget_policy_id` and `usage_policy_id`. |
| `compute_max_instances` | integer | no | not tested | Maximum number of app instances the app is configured to run. Must be set together with `compute_min_instances`. |
| `compute_min_instances` | integer | no | not tested | Minimum number of app instances the app is configured to run. Must be set together with `compute_max_instances`. |
| `compute_size` | enum: MEDIUM, LARGE, XLARGE | no | not tested | Size of the compute instances the app runs on. Defaults to MEDIUM. Larger sizes provide more CPU and memory at a higher hourly cost. Leave unset for an app in a space: apps in a space always run on space compute and reject any other size. See https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size. |
| `config` | object | no | not tested |  |
| `config.command` | array of string | no | not tested |  |
| `config.env` | array of object | no | not tested |  |
| `config.env[].name` | string | yes | not tested |  |
| `config.env[].value` | string | no | not tested |  |
| `config.env[].value_from` | string | no | not tested |  |
| `description` | string | no | tested on CLI 1.31.0 | The description of the app. |
| `forward_user_access_token` | boolean | no | not tested | [Private Preview] Forward the user's access token to the app. Requires stopping and starting app compute to take effect. |
| `git_repository` | object | no | not tested | Git repository configuration for app deployments. When specified, deployments can reference code from this repository by providing only the git reference (branch, tag, or commit). |
| `git_repository.auto_deploy` | boolean | no | not tested | When true, automatically deploys the app on push events to the branch configured in the app's deployment_source.git_source. |
| `git_repository.caller_credential_id` | integer | no | not tested | ID of a personal access token Git credential owned by the caller, used to grant the app's service principal access to this repository. |
| `git_repository.provider` | string | yes | not tested | Git provider. Case insensitive. Supported values: gitHub, gitHubEnterprise, bitbucketCloud, bitbucketServer, azureDevOpsServices, gitLab, gitLabEnterpriseEdition, awsCodeCommit. |
| `git_repository.url` | string | yes | not tested | URL of the Git repository. |
| `git_source` | object | no | not tested | Git source configuration for app deployments. Specifies which git reference (branch, tag, or commit) to use when deploying the app. Used in conjunction with git_repository to deploy code directly from git. The source_code_path within git_source specifies the relative path to the app code within the repository. |
| `git_source.branch` | string | no | not tested | Git branch to checkout. |
| `git_source.commit` | string | no | not tested | Git commit SHA to checkout. |
| `git_source.source_code_path` | string | no | not tested | Relative path to the app source code within the Git repository. If not specified, the root of the repository is used. |
| `git_source.tag` | string | no | not tested | Git tag to checkout. |
| `lifecycle` | object | no | not tested | Settings that control the deployment lifecycle of the resource, such as preventing it from being destroyed. |
| `lifecycle.depends_on` | array of object | no | not tested | Resources that must be deployed before this resource and deleted after it. Unlike variable references, this only affects ordering. |
| `lifecycle.depends_on[].resource` | string | yes | not tested | Key of the resource to depend on, as `foo` or `jobs.foo`, or of its grants or permissions, as `schemas.foo.grants`. |
| `lifecycle.prevent_destroy` | boolean | no | not tested | Lifecycle setting to prevent the resource from being destroyed. |
| `lifecycle.started` | boolean | no | not tested | Lifecycle setting to deploy the resource in started mode. Only supported for apps, clusters, and sql_warehouses. |
| `name` | string | yes | tested on CLI 1.31.0 | The name of the app. The name must contain only lowercase alphanumeric characters and hyphens. It must be unique within the workspace. |
| `permissions` | array of object | no | not tested | The permissions to apply to this resource. |
| `permissions[].group_name` | string | no | not tested | The name of the group granted the permission level. |
| `permissions[].level` | enum: CAN_MANAGE, CAN_USE | yes | not tested | The permission level to apply. The allowed levels depend on the resource type. |
| `permissions[].service_principal_name` | string | no | not tested | The name of the service principal granted the permission level. |
| `permissions[].user_name` | string | no | not tested | The name of the user granted the permission level. |
| `resources` | array of object | no | not tested | Databricks resources the app depends on. Each entry grants the app's service principal the listed permission on one resource and makes that resource available to the app under the entry's name. |
| `resources[].app` | object | no | not tested | Another app in the workspace that this app is granted access to. |
| `resources[].app.name` | string | no | not tested | Name of the app to grant access to. |
| `resources[].app.permission` | enum: CAN_USE | no | not tested | Permission to grant on that app. |
| `resources[].database` | object | no | not tested | Lakebase Provisioned database the app is granted access to. |
| `resources[].database.database_name` | string | yes | not tested | Name of the database within the instance. |
| `resources[].database.instance_name` | string | yes | not tested | Name of the Lakebase database instance. |
| `resources[].database.permission` | enum: CAN_CONNECT_AND_CREATE | yes | not tested | Permission to grant the app on the database. |
| `resources[].description` | string | no | not tested | Description of the App Resource. |
| `resources[].experiment` | object | no | not tested | MLflow experiment the app is granted access to. |
| `resources[].experiment.experiment_id` | string | yes | not tested | ID of the MLflow experiment. |
| `resources[].experiment.permission` | enum: CAN_MANAGE, CAN_EDIT, CAN_READ | yes | not tested | Permission to grant the app on the experiment. |
| `resources[].genie_space` | object | no | not tested | Genie space the app is granted access to. |
| `resources[].genie_space.name` | string | yes | not tested |  |
| `resources[].genie_space.permission` | enum: CAN_MANAGE, CAN_EDIT, CAN_RUN, CAN_VIEW | yes | not tested | Permission to grant the app on the Genie space. |
| `resources[].genie_space.space_id` | string | yes | not tested | ID of the Genie space. |
| `resources[].job` | object | no | not tested | Lakeflow job the app is granted access to. |
| `resources[].job.id` | string | yes | not tested | Id of the job to grant permission on. |
| `resources[].job.permission` | enum: CAN_MANAGE, IS_OWNER, CAN_MANAGE_RUN, CAN_VIEW | yes | not tested | Permissions to grant on the Job. Supported permissions are: "CAN_MANAGE", "IS_OWNER", "CAN_MANAGE_RUN", "CAN_VIEW". |
| `resources[].name` | string | yes | not tested | Key that identifies the resource within the app. The app configuration (app.yaml) references the resource by this key. |
| `resources[].postgres` | object | no | not tested | Lakebase Autoscaling Postgres database the app is granted access to. |
| `resources[].postgres.branch` | string | no | not tested | Resource name of the Lakebase Autoscaling branch, in the form `projects/{project}/branches/{branch}`. |
| `resources[].postgres.database` | string | no | not tested | Resource name of the database within the branch, in the form `projects/{project}/branches/{branch}/databases/{database}`. |
| `resources[].postgres.permission` | enum: CAN_CONNECT_AND_CREATE | no | not tested | Permission to grant the app on the database. |
| `resources[].secret` | object | no | not tested | Secret the app is granted access to. |
| `resources[].secret.key` | string | yes | not tested | Key of the secret to grant permission on. |
| `resources[].secret.permission` | enum: READ, WRITE, MANAGE | yes | not tested | Permission to grant on the secret scope. For secrets, only one permission is allowed. Permission must be one of: "READ", "WRITE", "MANAGE". |
| `resources[].secret.scope` | string | yes | not tested | Scope of the secret to grant permission on. |
| `resources[].serving_endpoint` | object | no | not tested | Model serving endpoint the app is granted access to. |
| `resources[].serving_endpoint.name` | string | yes | not tested | Name of the serving endpoint to grant permission on. |
| `resources[].serving_endpoint.permission` | enum: CAN_MANAGE, CAN_QUERY, CAN_VIEW | yes | not tested | Permission to grant on the serving endpoint. Supported permissions are: "CAN_MANAGE", "CAN_QUERY", "CAN_VIEW". |
| `resources[].sql_warehouse` | object | no | not tested | SQL warehouse the app is granted access to. |
| `resources[].sql_warehouse.id` | string | yes | not tested | Id of the SQL warehouse to grant permission on. |
| `resources[].sql_warehouse.permission` | enum: CAN_MANAGE, CAN_USE, IS_OWNER | yes | not tested | Permission to grant on the SQL warehouse. Supported permissions are: "CAN_MANAGE", "CAN_USE", "IS_OWNER". |
| `resources[].uc_securable` | object | no | not tested | Unity Catalog securable (volume, table, function, connection or model service) the app is granted a privilege on. |
| `resources[].uc_securable.permission` | enum: READ_VOLUME, WRITE_VOLUME, SELECT, EXECUTE, USE_CONNECTION, MODIFY | yes | not tested | Privilege to grant the app on the securable. The privilege must be valid for the securable type, such as READ_VOLUME for a volume or SELECT for a table. |
| `resources[].uc_securable.securable_full_name` | string | yes | not tested | Full name of the Unity Catalog securable. For volumes, tables and functions this is the three-level catalog.schema.object name. |
| `resources[].uc_securable.securable_type` | enum: VOLUME, TABLE, FUNCTION, CONNECTION, MODEL_SERVICE | yes | not tested | Kind of Unity Catalog securable that `securable_full_name` refers to. |
| `source_code_path` | string | no | tested on CLI 1.31.0 | Workspace file system path of the app source code. On create, the app is deployed from this path. Alternative to `git_source`. |
| `space` | string | no | not tested | [Beta] Name of the space this app belongs to. |
| `telemetry_export_destinations` | array of object | no | not tested | Destinations that receive the app's OpenTelemetry logs, metrics and traces. Changes take effect when the app is next deployed. |
| `telemetry_export_destinations[].unity_catalog` | object | no | not tested | Unity Catalog tables that receive the telemetry. |
| `telemetry_export_destinations[].unity_catalog.logs_table` | string | yes | not tested | Three-level name of the Unity Catalog table that receives OpenTelemetry logs. The table is created if it does not exist. |
| `telemetry_export_destinations[].unity_catalog.metrics_table` | string | yes | not tested | Three-level name of the Unity Catalog table that receives OpenTelemetry metrics. The table is created if it does not exist. |
| `telemetry_export_destinations[].unity_catalog.traces_table` | string | yes | not tested | Three-level name of the Unity Catalog table that receives OpenTelemetry traces (spans). The table is created if it does not exist. |
| `thumbnail_path` | string | no | not tested | The local path of a PNG or JPEG image of at most 250 KB to show as the app's thumbnail in the Apps UI, relative to the defining YAML file. Removing it deletes the thumbnail. |
| `usage_policy_id` | string | no | not tested | [Public Preview] ID of the usage policy that the app's compute usage is attributed to. Alternative to `budget_policy_id`. |
| `user_api_scopes` | array of string | no | not tested | [Public Preview] API scopes the app requests for user authorization. The user access token that Databricks forwards to the app is limited to these scopes plus the default identity scopes, so the app can act on the user's behalf only within them. Workspace admins can restrict which scopes apps in the workspace may request. See https://docs.databricks.com/aws/en/dev-tools/databricks-apps/auth. |
<!-- generated-end:apps -->

## Permissions for this object
App levels from the [permissions page](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions): `CAN_MANAGE`, `CAN_USE`. Not tested yet (see [permissions](../core/permissions.md)).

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

## Deploy from GitHub
OAuth M2M and workload identity federation setups are in [auth/](../auth/README.md). A workflow for this object is not part of this release of the guide.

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
- [Declarative Automation Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
