# Troubleshooting

Tested with Databricks CLI 1.31.0.

Every error below was seen while building this repository. They are grouped by the message you see, and each entry links to the page that explains it in context.

## Variables and sign-in

### `Error: no value assigned to required variable <name>`
A variable has no default and nothing set it. The CLI names one missing variable at a time.
Fix: set it with `--var <name>=<value>`, `BUNDLE_VAR_<name>`, or a `variables` entry in the target. See [variables and targets](variables-and-targets.md) and the [jobs guide](../jobs/README.md#4-databricksyml-explained-line-by-line).

### `cannot configure default credentials`
The message appears for more than one cause. Check these two:
- A profile with `host`, `client_id` and `scopes` but no `auth_type`, with the client secret in the environment (tested). Add `auth_type = oauth-m2m` to the profile.
- A secret created with limited scopes (for example jobs only), used without a profile that sets `scopes`, failed at the first call in our first scope run. The SDK requests the `all-apis` scope unless the profile sets `scopes`.

See [scope test](../experiments/scope-test/README.md) and [auth](../auth/README.md).

### `databricks auth describe` shows `pat` although you signed in with OAuth
An exported `DATABRICKS_TOKEN` with `DATABRICKS_HOST` replaces the profile. Unset both, or sign in again with a clean shell. See [variables and targets](variables-and-targets.md#an-exported-token-overrides-your-oauth-login).

### A deploy used the wrong catalog or schema
`BUNDLE_VAR_*` variables in your shell replace the defaults in `databricks.yml` without a message. See [variables and targets](variables-and-targets.md#bundle_var_-overrides-the-defaults-in-databricksyml).

### `github-oidc auth: ... TOKEN_INVALID (Ensure a valid federation policy has been configured)`
No federation policy on the service principal matches the GitHub token. The message lists the issuer, subject and audience the policy needs. Create the policy with exactly those values. See [auth](../auth/README.md#without-a-matching-policy-tested).

## Validate and deploy

### `Error: Missing required cluster or environment settings`
A Python script task on serverless needs an environment. Add `environments` and `environment_key`. See [jobs, section 12](../jobs/README.md#12-errors-we-hit).

### `Warning: Pattern <name> does not match any files`
A `sync.exclude` entry matches nothing. List only files that exist. See [jobs, section 12](../jobs/README.md#12-errors-we-hit).

### `Error: path <path> is not contained in sync root path`
A path in a Python-defined resource points outside the bundle. In `databricks-bundles` code, paths such as `src/write_orders.py` are relative to the folder that holds `databricks.yml`, not to the Python file. See [Python](python.md).

### An empty `.bundle/<name>` folder appears after `bundle validate`
`validate` creates it. Delete it with `databricks workspace delete --recursive <path>`. See [commands](commands.md#validate-creates-a-folder).

### Deploying uploads the README and other files
`bundle deploy` uploads the whole folder unless `sync.exclude` lists the files. See [jobs](../jobs/README.md#4-databricksyml-explained-line-by-line).

## Permissions and run_as

### `Cannot bind the service principal provided in 'run_as' field ... must have 'servicePrincipal.user' role on the service principal. (403 PERMISSION_DENIED)`
Your user needs the Service Principal User role on that service principal. See [permissions](permissions.md#run_as-a-service-principal-the-403-and-the-fix).

### `The user '<application-id>' does not have access to Databricks Workspace.`
A job that runs as a service principal failed to start because the principal had not been added to the workspace. Add it to the workspace with the `workspace-access` entitlement (workspace settings, Identity and access, Service principals). The same message ended the `job_runs` step of a production deploy in the [jobs examples](../jobs/examples/README.md).

## Jobs

### `Unable to access the notebook "<path>" in the repository.`
A `git_source` notebook is not on the branch, or the run identity cannot read it. Push the file or correct the path. See [jobs, section 12](../jobs/README.md#12-errors-we-hit).

### `[SCHEMA_NOT_FOUND] The schema <catalog>.<schema> cannot be found`
A job wrote to a schema that does not exist. The default Python template from `bundle init` sets `schema` to your short user name and expects it to exist. Create the schema, or deploy with `--var schema=<existing schema>`. See the [first bundle](../README.md#your-first-bundle-in-5-minutes).

## Pipelines

### `Table ... is already managed by pipeline <old-id>. A table can be managed by only one pipeline at a time.`
Destroy kept the tables of a deleted pipeline, and a new pipeline writes the same table. Run the `ALTER ... SET TBLPROPERTIES('pipelines.pipelineId' = '<new-id>')` from the message, or give each deploy its own schema. See [pipelines](../pipelines/README.md#12-errors-we-hit).

### `[EXPECTATION_VIOLATION.VERBOSITY_ALL] Flow '<table>' failed to meet the expectation.`
A pipeline table has `ON VIOLATION FAIL UPDATE` and a row broke the rule. Fix the data or relax the expectation. See [pipelines](../pipelines/README.md#12-errors-we-hit).

### Destroy says it deletes the tables, and they remain
With `cascade_on_destroy` omitted the tables are retained. Set it to `true` to delete them or to `false` to retain them with an accurate message. See [pipelines](../pipelines/README.md#12-errors-we-hit).

## Dashboards

### `Error: cannot create resources.dashboards.<key>: [Request Validation] invalid warehouse ID [<id>] (400 INVALID_PARAMETER_VALUE)`
The warehouse ID does not exist. `bundle validate` does not check it, so it fails at deploy. Use an ID from `databricks warehouses list`, or a `lookup.warehouse` variable. See [dashboards](../dashboards/README.md#12-errors-we-hit).

### `Error: both file_path and serialized_dashboard are set; specify only one`
Keep one of the two fields.

### `Error: the deployment requires destructive actions, but the current console does not support prompting.`
A bound dashboard sits in a different folder than the bundle's, so the plan says `recreate`. Set `parent_path` to the existing folder, then deploy. See [dashboards](../dashboards/README.md#existing-dashboards-generate-and-bind-tested).

### `Warning: Generated configuration is not included in the bundle`
`bundle generate` wrote a resource file that `include` does not match, so nothing is deployed. Add `resources/*.yml` to `include`.

## Apps

### `Error: cannot create resources.apps.<key>: App name must contain only lowercase letters, numbers, and dashes.`
Use lowercase letters, numbers and dashes, 2 to 30 characters. `bundle validate` does not check the name, so it fails at deploy. See [apps](../apps/README.md#12-errors-we-hit).

### `Error: Duplicate app source code path`
Two apps in the bundle share one `source_code_path`. Give each app its own folder.

### `Failed to create app <name>. An app with the same name already exists. (409 ALREADY_EXISTS)`
A destroyed app is removed in the background, or the app exists and is not bound. Wait until `databricks apps list` no longer shows it, or run `bundle deployment bind` first.

### `Error: Both source_code_path and git_source fields are set`
Keep one of the two fields.

## Existing resources

### Deploying creates a second copy of a job you generated
`bundle generate` does not link the job to the bundle. Run `bundle deployment bind` first. See [existing resources](existing-resources.md).
