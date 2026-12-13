# Configuration: every top-level key

Tested with Databricks CLI 1.31.0.

 Keys come from `databricks bundle schema`. Explanations link to the [bundle configuration page](https://docs.databricks.com/dev-tools/bundles/settings).

- `bundle`: name, target defaults, Git settings. `bundle.name` is required in practice (tested).
- `include`: other YAML files to merge.
- `variables`: see [variables and targets](variables-and-targets.md).
- `resources`: the objects to deploy. 44 types in the schema; the first four have projects in this repo.
- `targets`: per-environment overrides.
- `workspace`: host, `root_path`, `file_path` and similar (tested: `root_path`).
- `permissions`, `run_as`: see [permissions](permissions.md).
- `artifacts`, `sync`, `scripts`, `presets`, `python`, `experimental`: described in the schema table below. Not tested.
- `environments`: appears in the schema; the docs call targets the current key. Not tested.

The table lists each top-level key and one level of children for `targets`, `resources` and `environments`, because those repeat the whole structure.

## Resource types
The 44 resource types in the [supported resources table](https://docs.databricks.com/dev-tools/bundles/resources). The second column comes from the [engine guide](https://docs.databricks.com/dev-tools/bundles/direct).

| Resource type | Direct engine only |
|---|---|
| job | no |
| job_run | yes |
| pipeline | no |
| dashboard | no |
| app | no |
| catalog | yes |
| schema | no |
| volume | no |
| external_location | yes |
| registered_model | no |
| secret | yes |
| quality_monitor | no |
| data_quality_monitor | yes |
| sql_warehouse | no |
| cluster | no |
| cluster_policy | yes |
| instance_pool | yes |
| alert | no |
| secret_scope | no |
| experiment | no |
| model (legacy) | no |
| model_serving_endpoint | no |
| database_catalog | no |
| database_instance | no |
| synced_database_table | no |
| vector_search_endpoint | yes |
| vector_search_index | no |
| feature | yes |
| feature_spec | yes |
| materialization_set | yes |
| genie_spaces | yes |
| genie_agents | yes |
| mcp_service | yes |
| model_service | yes |
| model_provider_service | yes |
| postgres_branch | no |
| postgres_catalog | no |
| postgres_data_api | no |
| postgres_database | no |
| postgres_endpoint | no |
| postgres_project | no |
| postgres_role | no |
| postgres_snapshot_schedule | yes |
| postgres_synced_table | no |

## Every field
<!-- generated-start:top-level -->
Generated from `databricks bundle schema`, CLI v1.31.0. Do not edit between the markers.

| Field path | Type | Required | Stage | Tested | Description |
|---|---|---|---|---|---|
| `artifacts` | map of object | no |  | not tested | Defines the attributes to build an artifact |
| `artifacts.<name>.build` | string | no |  | not tested | An optional set of build commands to run locally before deployment. |
| `artifacts.<name>.dynamic_version` | boolean | no |  | not tested | Whether to patch the wheel version dynamically based on the timestamp of the whl file. If this is set to `true`, new code can be deployed without having to update the version in `setup.py` or `pyproject.toml`. This setting is only valid when `type` is set to `whl`. See [\_](/dev-tools/bundles/settings.md#bundle-syntax-mappings-artifacts). |
| `artifacts.<name>.executable` | string | no |  | not tested | The executable type. Valid values are `bash`, `sh`, and `cmd`. |
| `artifacts.<name>.files` | array of object | no |  | not tested | The relative or absolute path to the built artifact files. |
| `artifacts.<name>.files[].source` | string | yes |  | not tested | Required. The artifact source file. |
| `artifacts.<name>.git` | object | no |  | not tested | For a `tgz` artifact, snapshot this git ref instead of the working tree. Mutually exclusive with `build`. |
| `artifacts.<name>.git.branch` | string | no |  | not tested | The git branch to snapshot. |
| `artifacts.<name>.git.commit` | string | no |  | not tested | The git commit to snapshot. Takes precedence over `branch` when both are set. |
| `artifacts.<name>.include` | array of string | no |  | not tested | For a `tgz` artifact, subpaths of `path` to pack, relative to it; empty packs the whole `path`. `.gitignore` is honored; the bundle-wide sync include/exclude do not apply. Archive entries are named relative to `path`. Mutually exclusive with `build`. |
| `artifacts.<name>.path` | string | no |  | not tested | The local path of the directory for the artifact. |
| `artifacts.<name>.type` | string | no |  | not tested | The type of the artifact. Valid values are `whl`, `jar`, and `tgz`. Required if the artifact is a Python wheel. |
| `bundle` | object | no |  | tested on CLI 1.31.0 | The bundle attributes when deploying to this target. |
| `bundle.cluster_id` | string | no |  | not tested | The ID of a cluster to use to run the bundle. |
| `bundle.compute_id` | string | no |  | not tested | Deprecated. The ID of the compute to use to run the bundle. |
| `bundle.databricks_cli_version` | string | no |  | not tested | The Databricks CLI version to use for the bundle. |
| `bundle.deployment` | object | no |  | not tested | The definition of the bundle deployment |
| `bundle.deployment.deployment_id` | string | no |  | not tested | The ID the deployment metadata service assigned to this bundle's deployment. Output only. |
| `bundle.deployment.fail_on_active_runs` | boolean | no |  | not tested | Whether to fail on active runs. If this is set to true a deployment that is running can be interrupted. |
| `bundle.deployment.latest_version_id` | integer | no |  | not tested | The most recent version the deployment metadata service recorded for this deployment. Output only. |
| `bundle.deployment.lock` | object | no |  | not tested | The deployment lock attributes. |
| `bundle.deployment.lock.enabled` | boolean | no |  | not tested | Whether this lock is enabled. |
| `bundle.deployment.lock.force` | boolean | no |  | not tested | Whether to force this lock if it is enabled. |
| `bundle.engine` | enum: direct | no |  | not tested | The deployment engine to use. Valid values are `direct`. Takes priority over `DATABRICKS_BUNDLE_ENGINE` environment variable. Default is "direct". |
| `bundle.git` | object | no |  | not tested | The Git version control details that are associated with your bundle. |
| `bundle.git.branch` | string | no |  | not tested | The Git branch name. |
| `bundle.git.origin_url` | string | no |  | not tested | The origin URL of the repository. |
| `bundle.name` | string | yes |  | tested on CLI 1.31.0 | The name of the bundle. |
| `bundle.uuid` | string | no |  | not tested | Reserved. A Universally Unique Identifier (UUID) for the bundle that uniquely identifies the bundle in internal Databricks systems. This is generated when a bundle project is initialized using a Databricks template (using the `databricks bundle init` command). |
| `environments` | map of object | no |  | not tested |  |
| `environments.<name>.artifacts` | map of object | no |  | not tested | The artifacts to include in the target deployment. |
| `environments.<name>.bundle` | object | no |  | not tested | The bundle attributes when deploying to this target. |
| `environments.<name>.cluster_id` | string | no |  | not tested | The ID of the cluster to use for this target. |
| `environments.<name>.compute_id` | string | no |  | not tested | Deprecated. The ID of the compute to use for this target. |
| `environments.<name>.default` | boolean | no |  | not tested | Whether this target is the default target. |
| `environments.<name>.git` | object | no |  | not tested | The Git version control settings for the target. |
| `environments.<name>.mode` | string | no |  | not tested | The deployment mode for the target. |
| `environments.<name>.permissions` | array of object | no |  | not tested | The permissions for deploying and running the bundle in the target. |
| `environments.<name>.presets` | object | no |  | not tested | The deployment presets for the target. |
| `environments.<name>.resources` | object | no |  | not tested | The resource definitions for the target. |
| `environments.<name>.run_as` | object | no |  | not tested | The identity to use to run the bundle. |
| `environments.<name>.sync` | object | no |  | not tested | The local paths to sync to the target workspace when a bundle is run or deployed. |
| `environments.<name>.variables` | map of object | no |  | not tested | The custom variable definitions for the target. |
| `environments.<name>.workspace` | object | no |  | not tested | The Databricks workspace for the target. |
| `experimental` | object | no |  | not tested | Defines attributes for experimental features. |
| `experimental.deployment_history` | boolean | no |  | not tested | Whether to record deployment history using the deployment metadata service (DMS), which tracks what changed across deployments. When not set, history is recorded if Databricks has enrolled the workspace. |
| `experimental.immutable_folder` | boolean | no |  | not tested | Whether to deploy bundle files and artifacts as a single immutable snapshot. When true, all files are packaged into a content-addressed archive and workspace.file_path and workspace.artifact_path are set to the resulting location. |
| `experimental.pydabs` | object | no |  | not tested | The PyDABs configuration. |
| `experimental.pydabs.enabled` | boolean | no |  | not tested | Whether or not PyDABs (Private Preview) is enabled |
| `experimental.python` | object | no |  | not tested | Configures loading of Python code defined with 'databricks-bundles' package. |
| `experimental.python.mutators` | array of string | no |  | not tested | Mutators contains a list of fully qualified function paths to mutator functions. Example: ["my_project.mutators:add_default_cluster"] |
| `experimental.python.resources` | array of string | no |  | not tested | Resources contains a list of fully qualified function paths to load resources defined in Python code. Example: ["my_project.resources:load_resources"] |
| `experimental.python.venv_path` | string | no |  | not tested | VEnvPath is path to the virtual environment. A relative path is relative to the bundle root. If enabled, Python code will execute within this environment. If disabled, it defaults to using the Python interpreter available in the current shell. |
| `experimental.python_wheel_wrapper` | boolean | no |  | not tested | Whether to use a Python wheel wrapper. |
| `experimental.scripts` | map of string | no |  | not tested | The commands to run. |
| `experimental.skip_artifact_cleanup` | boolean | no |  | not tested | Determines whether to skip cleaning up the .internal folder |
| `experimental.skip_name_prefix_for_schema` | boolean | no |  | not tested | Skip adding the prefix that is either set in `presets.name_prefix` or computed when `mode: development` is set, to the names of UC schemas defined in the bundle. |
| `experimental.use_legacy_run_as` | boolean | no |  | not tested | Whether to use the legacy run_as behavior. |
| `include` | array of string | no |  | not tested | Specifies a list of path globs that contain configuration files to include within the bundle. |
| `permissions` | array of object | no |  | tested on CLI 1.31.0 | Defines a permission for a specific entity. |
| `permissions[].group_name` | string | no |  | not tested | The name of the group granted the permission level. |
| `permissions[].level` | enum: CAN_MANAGE, CAN_RESTART, CAN_ATTACH_TO, IS_OWNER, CAN_MANAGE_RUN, CAN_VIEW, CAN_READ, CAN_RUN, CAN_EDIT, CAN_USE, CAN_MANAGE_STAGING_VERSIONS, CAN_MANAGE_PRODUCTION_VERSIONS, CAN_EDIT_METADATA, CAN_VIEW_METADATA, CAN_BIND, CAN_QUERY, CAN_MONITOR, CAN_CREATE, CAN_MONITOR_ONLY, CAN_CREATE_APP | yes |  | not tested | The permission level to apply. The allowed levels depend on the resource type. |
| `permissions[].service_principal_name` | string | no |  | not tested | The name of the service principal granted the permission level. |
| `permissions[].user_name` | string | no |  | not tested | The name of the user granted the permission level. |
| `presets` | object | no |  | not tested | Defines bundle deployment presets. |
| `presets.artifacts_dynamic_version` | boolean | no |  | not tested | Whether to enable dynamic_version on all artifacts. |
| `presets.jobs_max_concurrent_runs` | integer | no |  | not tested | The maximum concurrent runs for a job. |
| `presets.name_prefix` | string | no |  | not tested | The prefix for job runs of the bundle. |
| `presets.pipelines_development` | boolean | no |  | not tested | Whether pipeline deployments should be locked in development mode. |
| `presets.source_linked_deployment` | boolean | no |  | not tested | Whether to link the deployment to the bundle source. |
| `presets.tags` | map of string | no |  | not tested | The tags for the bundle deployment. |
| `presets.trigger_pause_status` | string | no |  | not tested | A pause status to apply to all job triggers and schedules. Valid values are PAUSED or UNPAUSED. |
| `python` | object | no |  | not tested |  |
| `python.mutators` | array of string | no |  | not tested | Mutators contains a list of fully qualified function paths to mutator functions. Example: ["my_project.mutators:add_default_cluster"] |
| `python.resources` | array of string | no |  | not tested | Resources contains a list of fully qualified function paths to load resources defined in Python code. Example: ["my_project.resources:load_resources"] |
| `python.venv_path` | string | no |  | not tested | VEnvPath is path to the virtual environment. A relative path is relative to the bundle root. If enabled, Python code will execute within this environment. If disabled, it defaults to using the Python interpreter available in the current shell. |
| `resources` | object | no |  | tested on CLI 1.31.0 | A Map that defines the resources for the bundle, where each key is the name of the resource, and the value is a Map that defines the resource. |
| `resources.alerts` | map of object | no |  | not tested | The alert definitions for the bundle, where each key is the name of the alert. |
| `resources.apps` | map of object | no |  | not tested | The app resource defines a Databricks app. |
| `resources.catalogs` | map of object | no |  | not tested | The catalog definitions for the bundle, where each key is the name of the catalog. |
| `resources.cluster_policies` | map of object | no |  | not tested | The cluster policy definitions for the bundle, where each key is the name of the cluster policy. |
| `resources.clusters` | map of object | no |  | not tested | The cluster definitions for the bundle, where each key is the name of a cluster. |
| `resources.dashboards` | map of object | no |  | not tested | The dashboard definitions for the bundle, where each key is the name of the dashboard. |
| `resources.data_quality_monitors` | map of object | no |  | not tested | The data quality monitor definitions for the bundle, where each key is the name of the data quality monitor. |
| `resources.database_catalogs` | map of object | no |  | not tested | The database catalog definitions for the bundle, where each key is the name of the database catalog. |
| `resources.database_instances` | map of object | no |  | not tested | The database instance definitions for the bundle, where each key is the name of the database instance. |
| `resources.experiments` | map of object | no |  | not tested | The experiment definitions for the bundle, where each key is the name of the experiment. |
| `resources.external_locations` | map of object | no |  | not tested | The external location definitions for the bundle, where each key is the name of the external location. |
| `resources.feature_specs` | map of object | no |  | not tested | The feature spec definitions for the bundle, where each key is the name of the feature spec. |
| `resources.features` | map of object | no |  | not tested | The feature definitions for the bundle, where each key is the name of the feature. |
| `resources.genie_agents` | map of object | no |  | not tested | The Genie agent definitions for the bundle, where each key is the name of the agent. |
| `resources.genie_spaces` | map of object | no |  | not tested | The Genie space definitions for the bundle, where each key is the name of the Genie space. |
| `resources.instance_pools` | map of object | no |  | not tested | The instance pool definitions for the bundle, where each key is the name of the instance pool. |
| `resources.job_runs` | map of object | no |  | not tested | The job run definitions for the bundle, where each key is the name of the job run. Each job run triggers a run of an existing job as part of bundle deployment. The deployment waits for the run to finish and fails if it does not succeed, so other resources can reference the run's outcome, for example `${resources.job_runs.<name>.state.result_state}`. A run that did not succeed is run again on the next deployment. |
| `resources.jobs` | map of object | no |  | not tested | The job definitions for the bundle, where each key is the name of the job. |
| `resources.materialization_sets` | map of object | no |  | not tested | The materialization set definitions for the bundle, where each key is the name of the materialization set. |
| `resources.mcp_services` | map of object | no |  | not tested | The MCP service definitions for the bundle, where each key is the name of the MCP service. |
| `resources.model_provider_services` | map of object | no |  | not tested | The model provider service definitions for the bundle, where each key is the name of the model provider service. |
| `resources.model_services` | map of object | no |  | not tested | The model service definitions for the bundle, where each key is the name of the model service. |
| `resources.model_serving_endpoints` | map of object | no |  | not tested | The model serving endpoint definitions for the bundle, where each key is the name of the model serving endpoint. |
| `resources.models` | map of object | no |  | not tested | The model definitions for the bundle, where each key is the name of the model. |
| `resources.pipelines` | map of object | no |  | not tested | The pipeline definitions for the bundle, where each key is the name of the pipeline. |
| `resources.postgres_branches` | map of object | no |  | not tested | The Postgres branch definitions for the bundle, where each key is the name of the branch. Each entry defines a branch of a Lakebase Autoscaling project, holding its own copy of the project's databases and roles. |
| `resources.postgres_catalogs` | map of object | no |  | not tested | The Postgres catalog definitions for the bundle, where each key is the name of the catalog. Each entry binds a Unity Catalog catalog to a Postgres database on a Lakebase Autoscaling branch. |
| `resources.postgres_data_apis` | map of object | no |  | not tested | The Postgres Data API definitions for the bundle, where each key is the name of the Data API. Each entry enables and configures the Data API (a REST interface) of a database on a Lakebase Autoscaling branch. Removing an entry turns off the Data API; the database and its data are not affected. |
| `resources.postgres_databases` | map of object | no |  | not tested | The Postgres database definitions for the bundle, where each key is the name of the database. Each entry defines a database on a Lakebase Autoscaling branch. |
| `resources.postgres_endpoints` | map of object | no |  | not tested | The Postgres endpoint definitions for the bundle, where each key is the name of the endpoint. Each entry defines a compute endpoint that serves queries for a Lakebase Autoscaling branch. |
| `resources.postgres_projects` | map of object | no |  | not tested | The Postgres project definitions for the bundle, where each key is the name of the project. Each entry defines a Lakebase Autoscaling project, the top-level container for branches, endpoints, databases, and roles. |
| `resources.postgres_roles` | map of object | no |  | not tested | The Postgres role definitions for the bundle, where each key is the name of the role. Each entry defines a role on a Lakebase Autoscaling branch, optionally backed by a Databricks identity. |
| `resources.postgres_snapshot_schedules` | map of object | no |  | not tested | The Postgres snapshot schedule definitions for the bundle, where each key is the name of the snapshot schedule. Each entry configures the automatic-snapshot cadences for a branch of a Lakebase Autoscaling project. |
| `resources.postgres_synced_tables` | map of object | no |  | not tested | The Postgres synced table definitions for the bundle, where each key is the name of the synced table. Each entry continuously replicates a Unity Catalog Delta source table into a Postgres table on a Lakebase Autoscaling instance. |
| `resources.quality_monitors` | map of object | no |  | not tested | The quality monitor definitions for the bundle, where each key is the name of the quality monitor. |
| `resources.registered_models` | map of object | no |  | not tested | The registered model definitions for the bundle, where each key is the name of the Unity Catalog registered model. |
| `resources.schemas` | map of object | no |  | not tested | The schema definitions for the bundle, where each key is the name of the schema. |
| `resources.secret_scopes` | map of object | no |  | not tested | The secret scope definitions for the bundle, where each key is the name of the secret scope. |
| `resources.secrets` | map of object | no |  | not tested | The Unity Catalog secret definitions for the bundle, where each key is the name of the secret. |
| `resources.sql_warehouses` | map of object | no |  | not tested | The SQL warehouse definitions for the bundle, where each key is the name of the warehouse. |
| `resources.synced_database_tables` | map of object | no |  | not tested | The synced database table definitions for the bundle, where each key is the name of the synced database table. |
| `resources.vector_search_endpoints` | map of object | no |  | not tested | The vector search endpoint definitions for the bundle, where each key is the name of the vector search endpoint. |
| `resources.vector_search_indexes` | map of object | no |  | not tested | The vector search index definitions for the bundle, where each key is the name of the vector search index. |
| `resources.volumes` | map of object | no |  | not tested | The volume definitions for the bundle, where each key is the name of the volume. |
| `run_as` | object | no |  | tested on CLI 1.31.0 | The identity to use when running Declarative Automation Bundles resources. |
| `run_as.group_name` | string | no | GA | not tested | Group name of an account group assigned to the workspace. When set, all tasks run as the group and the group's permissions are used for data access. Setting this field requires being a member of the group, or having the `Assume` permission on the group. |
| `run_as.service_principal_name` | string | no | GA | not tested | The application ID of an active service principal. Setting this field requires the `servicePrincipal/user` role. |
| `run_as.user_name` | string | no | GA | not tested | The email of an active workspace user. Non-admin users can only set this field to their own email. |
| `scripts` | map of object | no |  | not tested |  |
| `scripts.<name>.content` | string | yes |  | not tested |  |
| `scripts.<name>.env` | map of string | no |  | not tested | A map of environment variables to export when running the script. Values may reference `${bundle.*}`, `${workspace.*}`, and `${var.*}` and are resolved before the script runs; reference them from `content` with `$NAME`. |
| `sync` | object | no |  | not tested | The files and file paths to include or exclude in the bundle. |
| `sync.exclude` | array of string | no |  | not tested | A list of files or folders to exclude from the bundle. |
| `sync.include` | array of string | no |  | not tested | A list of files or folders to include in the bundle. |
| `sync.paths` | array of string | no |  | not tested | The local folder paths, which can be outside the bundle root, to synchronize to the workspace when the bundle is deployed. |
| `targets` | map of object | no |  | tested on CLI 1.31.0 | Defines deployment targets for the bundle. |
| `targets.<name>.artifacts` | map of object | no |  | not tested | The artifacts to include in the target deployment. |
| `targets.<name>.bundle` | object | no |  | not tested | The bundle attributes when deploying to this target. |
| `targets.<name>.cluster_id` | string | no |  | not tested | The ID of the cluster to use for this target. |
| `targets.<name>.compute_id` | string | no |  | not tested | Deprecated. The ID of the compute to use for this target. |
| `targets.<name>.default` | boolean | no |  | tested on CLI 1.31.0 | Whether this target is the default target. |
| `targets.<name>.git` | object | no |  | not tested | The Git version control settings for the target. |
| `targets.<name>.mode` | string | no |  | tested on CLI 1.31.0 | The deployment mode for the target. |
| `targets.<name>.permissions` | array of object | no |  | not tested | The permissions for deploying and running the bundle in the target. |
| `targets.<name>.presets` | object | no |  | not tested | The deployment presets for the target. |
| `targets.<name>.resources` | object | no |  | not tested | The resource definitions for the target. |
| `targets.<name>.run_as` | object | no |  | not tested | The identity to use to run the bundle. |
| `targets.<name>.sync` | object | no |  | not tested | The local paths to sync to the target workspace when a bundle is run or deployed. |
| `targets.<name>.variables` | map of object | no |  | not tested | The custom variable definitions for the target. |
| `targets.<name>.workspace` | object | no |  | tested on CLI 1.31.0 | The Databricks workspace for the target. |
| `variables` | map of object | no |  | tested on CLI 1.31.0 | A Map that defines the custom variables for the bundle, where each key is the name of the variable, and the value is a Map that defines the variable. |
| `variables.<name>.default` | object | no |  | not tested | The default value for the variable. |
| `variables.<name>.description` | string | no |  | not tested | The description of the variable |
| `variables.<name>.lookup` | object | no |  | not tested | The name of the alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, pipeline, query, service_principal, or warehouse object for which to retrieve an ID. |
| `variables.<name>.lookup.alert` | string | no |  | not tested | The name of the alert for which to retrieve an ID. |
| `variables.<name>.lookup.cluster` | string | no |  | not tested | The name of the cluster for which to retrieve an ID. |
| `variables.<name>.lookup.cluster_policy` | string | no |  | not tested | The name of the cluster_policy for which to retrieve an ID. |
| `variables.<name>.lookup.dashboard` | string | no |  | not tested | The name of the dashboard for which to retrieve an ID. |
| `variables.<name>.lookup.instance_pool` | string | no |  | not tested | The name of the instance_pool for which to retrieve an ID. |
| `variables.<name>.lookup.job` | string | no |  | not tested | The name of the job for which to retrieve an ID. |
| `variables.<name>.lookup.metastore` | string | no |  | not tested | The name of the metastore for which to retrieve an ID. |
| `variables.<name>.lookup.notification_destination` | string | no |  | not tested | The name of the notification_destination for which to retrieve an ID. |
| `variables.<name>.lookup.pipeline` | string | no |  | not tested | The name of the pipeline for which to retrieve an ID. |
| `variables.<name>.lookup.query` | string | no |  | not tested | The name of the query for which to retrieve an ID. |
| `variables.<name>.lookup.service_principal` | string | no |  | not tested | The name of the service_principal for which to retrieve an ID. |
| `variables.<name>.lookup.warehouse` | string | no |  | not tested | The name of the warehouse for which to retrieve an ID. |
| `variables.<name>.sensitive` | boolean | no |  | not tested | Whether the variable holds a secret. A variable used as the value of a secret is sensitive by default. The value of a sensitive variable is redacted in the output of `bundle validate -o json`, and the variable can only be used as the value of a sensitive resource field, such as the value of a secret, or in the definition of another sensitive variable. |
| `variables.<name>.type` | string | no |  | not tested | The type of the variable. |
| `workspace` | object | no |  | tested on CLI 1.31.0 | Defines the Databricks workspace for the bundle. |
| `workspace.account_id` | string | no |  | not tested | The Databricks account ID. |
| `workspace.artifact_path` | string | no |  | not tested | The artifact path to use within the workspace for both deployments and job runs |
| `workspace.auth_type` | string | no |  | not tested | The authentication type. |
| `workspace.azure_client_id` | string | no |  | not tested | The Azure client ID |
| `workspace.azure_environment` | string | no |  | not tested | The Azure environment |
| `workspace.azure_login_app_id` | string | no |  | not tested | The Azure login app ID |
| `workspace.azure_tenant_id` | string | no |  | not tested | The Azure tenant ID |
| `workspace.azure_use_msi` | boolean | no |  | not tested | Whether to use MSI for Azure |
| `workspace.azure_workspace_resource_id` | string | no |  | not tested | The Azure workspace resource ID |
| `workspace.client_id` | string | no |  | not tested | The client ID for the workspace |
| `workspace.experimental_is_unified_host` | boolean | no |  | not tested | Deprecated: no-op. Unified hosts are now detected automatically from /.well-known/databricks-config. Retained for schema compatibility with existing databricks.yml files. |
| `workspace.file_path` | string | no |  | not tested | The file path to use within the workspace for both deployments and job runs |
| `workspace.google_service_account` | string | no |  | not tested | The Google service account name |
| `workspace.host` | string | no |  | not tested | The Databricks workspace host URL |
| `workspace.profile` | string | no |  | not tested | The Databricks workspace profile name |
| `workspace.resource_path` | string | no |  | not tested | The workspace resource path |
| `workspace.root_path` | string | no |  | tested on CLI 1.31.0 | The Databricks workspace root path |
| `workspace.state_path` | string | no |  | not tested | The workspace state path |
| `workspace.sync_mode` | enum: overwrite, in-place, immutable | no |  | not tested | How bundle files are made available to deployed resources. Valid values are `overwrite`, `in-place`, and `immutable`. Defaults to `in-place` for development deployments from the Databricks Workspace and to `overwrite` otherwise. |
| `workspace.workspace_id` | string | no |  | not tested | The Databricks workspace ID |
<!-- generated-end:top-level -->
