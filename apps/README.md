# Apps: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

This is the complete guide to Databricks Apps in a bundle (formerly Databricks Asset Bundles). It starts with one app you can deploy as it is, then covers the options worth knowing, each with YAML, why you would use it and a link to the documentation. Every field the resource accepts is in [REFERENCE.md](REFERENCE.md).

## 1. What it deploys
The main bundle in this folder creates one small Python app that answers every request with one line. `bundle deploy` creates the app and uploads the code, but does not start it. `bundle run` deploys the code and starts the app, and `bundle destroy` removes it.

The bundle in [examples/](examples/README.md) holds one app per option below, so each option can be deployed and started on its own.

## 2. Prerequisites
- Databricks CLI 1.31.0, signed in with `databricks auth login` ([auth](../auth/README.md)).
- Permission to create apps. A workspace limits how many apps it can hold, so destroy the apps you no longer need.
- For the examples: a SQL warehouse you can use, and `SELECT` on a table you own. [examples/README.md](examples/README.md) creates the table.
- A clean shell: no `DATABRICKS_TOKEN`, `DATABRICKS_HOST` or `BUNDLE_VAR_*` left over ([why](../core/variables-and-targets.md#two-traps-in-your-shell)).

## 3. Folder layout
```
apps/
├── databricks.yml            bundle name, variables, include, sync, targets
├── resources/hello.yml       the app
├── src/app.py                the app
├── src/app.yaml              the start command
├── examples/                 one app per option, its own bundle
├── REFERENCE.md              every field, generated
└── tested-fields.txt         fields we tested, read by the generator
```

## 4. databricks.yml explained line by line
```yaml
# Apps: one small Python app served by Databricks Apps.
bundle:
  name: dab-apps

variables:
  suffix:
    description: Short unique text added to names so repeated runs do not collide. Keep the app name under 30 characters.
    default: demo

include:
  - resources/*.yml

# Keep documentation and examples out of the workspace upload.
sync:
  exclude:
    - README.md
    - REFERENCE.md
    - tested-fields.txt
    - examples/**

targets:
  dev:
    mode: development
    default: true
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${var.suffix}
```
`bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated runs never collide. `include` pulls in the resource files. `sync.exclude` keeps documentation and examples out of the upload. The `dev` target uses development mode and a root path that carries the suffix.

`resources/hello.yml`:
```yaml
resources:
  apps:
    hello:
      name: dab-apps-${var.suffix}
      description: Serves a one-line page.
      source_code_path: ../src
```
`name` can hold only lowercase letters, numbers and dashes, and must be 2 to 30 characters. `source_code_path` is the folder that holds the code and `app.yaml`, relative to the resource file.

`src/app.yaml` holds the start command:
```yaml
command:
  - python
  - app.py
```

## 5. Options you need most often
Blocks under a heading marked "(tested)" are copied from [examples/](examples/), where they were deployed on CLI 1.31.0, or from a scratch bundle with the same fields. The other blocks come from the linked documentation. The examples read a small table, `dab_app_orders`, that [examples/README.md](examples/README.md) creates.

### Deploy, start and update (tested)
Your team wants the app to run what is in Git, not what someone started by hand. `bundle deploy` creates the app and uploads the code. The app stays stopped (`compute_status` `STOPPED`) until `bundle run <key>` starts it, which took about two minutes. After a code change, `bundle deploy` printed `1 unchanged` and the app had no new deployment. `bundle run` deployed the new code, and the app log then showed it. `bundle summary` showed `URL: (not deployed)` before and after the run, so take the URL from the output of `bundle run` or from `databricks apps get <app-name>`.

### Environment variables and the start command in the bundle (tested)
The same code runs in dev and production with different settings. Put the start command and the environment in the bundle with `config`, and each target can change them:
```yaml
resources:
  apps:
    configured:
      name: dab-apps-configured-${var.suffix}
      source_code_path: ../src/configured
      config:
        command:
          - python
          - app.py
        env:
          - name: GREETING
            value: hello from the bundle
          - name: WAREHOUSE_ID
            value_from: warehouse
          - name: ORDERS_TABLE
            value_from: orders
```
`value` sets a fixed value. `value_from` takes the value of an app resource by its `name` (next option). The app log showed `settings:` with the greeting, the table name and a warehouse ID. A `bundle run` created two deployments, and the log showed the settings line twice: first without the configured values, then with them. Read the last line. A `config` block in the bundle and an `app.yaml` in the source folder together deployed without an error, so keep one source of truth.

### Resources: give the app access to a warehouse or a table (tested)
The app should read a table without a token in its code. A resource grants the app's own service principal access, and `value_from` hands the app the name or ID:
```yaml
      resources:
        - name: warehouse
          sql_warehouse:
            id: ${var.warehouse_id}
            permission: CAN_USE
        - name: orders
          uc_securable:
            securable_type: TABLE
            securable_full_name: ${var.catalog}.${var.schema}.dab_app_orders
            permission: SELECT
```
`databricks apps get <app-name>` listed both resources, and `SHOW GRANTS` on the table showed `SELECT` for the app's service principal. A `value_from` that names a resource that is not declared deployed without an error, so check the names. The other resource types, with their permissions, are in the [apps resources documentation](https://docs.databricks.com/dev-tools/databricks-apps/resources) and in [REFERENCE.md](REFERENCE.md): `job`, `secret`, `serving_endpoint`, `genie_space`, `experiment`, `database`, `postgres`, `app` and `uc_securable` for volumes, functions, connections and model services.

### Start the app on deploy (tested)
A demo app should be up as soon as CI deploys it, with no second command. `lifecycle.started: true` starts the app on deploy:
```yaml
resources:
  apps:
    started:
      name: dab-apps-started-${var.suffix}
      source_code_path: ../src/started
      lifecycle:
        started: true
```
Right after `bundle deploy` the app showed `compute_status` `ACTIVE` and `app_status` `RUNNING`, and it was still running two minutes later.

### Compute size, API scopes and thumbnail (tested)
Some apps need more compute, call the SQL API as the signed-in user, or should look right in the Apps list. Each field below deployed and, where the app reports it, was read back with `databricks apps get`:
```yaml
resources:
  apps:
    settings:
      name: dab-apps-settings-${var.suffix}
      source_code_path: ../src/settings
      compute_size: LARGE
      user_api_scopes:
        - sql
      thumbnail_path: ../thumbnail.png
```
`compute_size: LARGE` and `user_api_scopes: ["sql"]` came back as set. `thumbnail_path` takes a PNG or JPEG of at most 250 KB, relative to the resource file. The schema marks `user_api_scopes` as Public Preview.

### Deploy the app from a Git repository (tested)
Your app code lives in its own repository and you want the bundle to deploy from it. Replace `source_code_path` with `git_repository` and `git_source`:
```yaml
resources:
  apps:
    from_git:
      name: dab-apps-git-${var.suffix}
      git_repository:
        url: https://github.com/<org>/<repo>
        provider: gitHub
      git_source:
        branch: main
        source_code_path: apps/src
```
With a public repository, `bundle run` built the app from the branch and started it, and the deployment showed `SUCCEEDED`. Set either `source_code_path` or `git_source`, not both (see Errors we hit). `git_source` also takes a `tag` or a `commit`. `git_repository.auto_deploy` deploys on push, and `caller_credential_id` holds the ID of a Git credential for private repositories ([resource fields](REFERENCE.md)).

### Several apps in one bundle (tested)
One deploy created two apps from two resource files and reported `2 created`. Each app needs its own `source_code_path`. Two apps that share a folder fail with the error under Errors we hit.

### Development and production mode (tested)
In development mode the app name keeps the name as written, without the `[dev <short name>]` prefix that jobs and pipelines get. Production mode validated without a `permissions` block, and a production deploy with this block created the app with the deploying user as `CAN_MANAGE`:
```yaml
targets:
  prod:
    mode: production
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/dab-apps/prod
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
```
The modes are described on the [deployment modes page](https://docs.databricks.com/dev-tools/bundles/deployment-modes).

### Existing apps: generate and bind (tested)
Someone created the app in the UI and you want the bundle to manage it. `bundle generate app` downloads the source and writes the YAML:
```bash
databricks bundle generate app --existing-app-name <app-name>
```
It wrote `src/app/` with the code and `resources/<name>.app.yml`, and printed `Warning: Generated configuration is not included in the bundle`. Add `resources/*.yml` to `include`. An app name is unique, so a deploy without a bind does not create a copy. It fails with `409 ALREADY_EXISTS` (see Errors we hit). Bind the app first:
```bash
databricks bundle deployment bind <resource-key> <app-name> --auto-approve
```
Then `bundle plan` showed `1 unchanged`. After `bundle deployment unbind <resource-key>` the app stays in the workspace. See [existing resources](../core/existing-resources.md). The CLI also has `databricks apps import`, an experimental command that imports an existing app as a bundle ([apps commands](https://docs.databricks.com/dev-tools/cli/reference/apps-commands)).

### Destroy is asynchronous (tested)
`bundle destroy` of a running app printed `Destroy: 1 deleted`, and the app stayed in the list as `DELETING` for about 20 seconds. A deploy with the same name right after the destroy failed with `409 ALREADY_EXISTS`, and the same deploy 15 seconds later created the app. Wait until `databricks apps list` no longer shows the app before you redeploy a name.

### Other settings from the documentation
- `budget_policy_id` and `usage_policy_id`: attribute the compute usage of the app to a policy (Public Preview in the schema).
- `compute_min_instances` and `compute_max_instances`: scale the number of instances, set together.
- `telemetry_export_destinations`: send logs, metrics and traces of the app to Unity Catalog tables.
- `space`: the space an app belongs to (Beta in the schema).
- `forward_user_access_token`: forward the user's access token to the app (Private Preview in the schema).
- Fields the workspace sets, which you do not write: `url`, `id`, `app_status`, `compute_status`, `service_principal_client_id`, `create_time` and `update_time`.

The field descriptions and status labels are in [REFERENCE.md](REFERENCE.md), and the app side (runtime, `app.yaml`, resources) is in the [Databricks Apps documentation](https://docs.databricks.com/dev-tools/databricks-apps/).

## 6. Permissions for this object
App levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_MANAGE` and `CAN_USE`. Tested with two test service principals that have no credentials ([experiments/permissions-test](../experiments/permissions-test/README.md)).

Per-app permissions (tested):
```yaml
resources:
  apps:
    use_app:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_USE
```
The permissions API showed `CAN_USE` on that app, and the deploying user as `CAN_MANAGE`.

Top-level permissions (tested): the allowed top-level levels for an app are `CAN_MANAGE`, `CAN_VIEW` and `CAN_RUN`. On an app without its own entry, each level landed like this:

| Top-level level | On an app without its own entry |
|---|---|
| `CAN_VIEW` | `CAN_USE` |
| `CAN_RUN` | no entry for the principal |
| `CAN_MANAGE` | `CAN_MANAGE` |

An app that lists the principal itself kept its own `CAN_USE` while the top-level level was `CAN_MANAGE` or `CAN_VIEW`. `CAN_USE` is not allowed as a top-level level.

Owner (tested): the deploying user shows `CAN_MANAGE`, and `admins` shows an inherited `CAN_MANAGE`.

## 7. Deploy from your machine
```bash
cd apps
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle run hello
```
Why: validate checks the YAML and your access, plan shows what deploy will change, deploy creates the app and uploads the code, run deploys the code and starts the app, then prints its URL.

## 8. Deploy from GitHub with OAuth machine-to-machine
Workflow: `.github/workflows/apps-oauth-m2m.yml`. It runs on `workflow_dispatch` only, with `contents: read`, one deploy at a time, and always ends with destroy. Add the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET`. The bundle needs no catalog or schema. The app name is `dab-apps-<run id>-<attempt>`, which stays under 30 characters. Setup of the service principal: [auth](../auth/README.md).
Result (tested): the workflow ran validate, deploy, run and destroy, all four steps succeeded, the app started, and destroy deleted it.

### Smallest tested scopes for this bundle
Tested in the [scope test](../experiments/scope-test/README.md) workflow, with an all-apis secret and these scopes in the profile.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `workspace,apps` | OK | OK | OK | OK |

`workspace` is needed first, because validate reads workspace files. `all-apis` works for every bundle and is the simple fallback. Profile setup is in [auth](../auth/README.md#scopes-for-bundle-deploys-tested).

## 9. Deploy from GitHub with workload identity federation
Databricks documents this as [OAuth token federation for GitHub Actions](https://docs.databricks.com/dev-tools/auth/provider-github): the CLI fetches a GitHub token and exchanges it for a Databricks token, so no Databricks secret is stored. A federation policy on the service principal must match the token's issuer, subject and audience. Workflow: `.github/workflows/apps-workload-identity.yml`, with `id-token: write` and `environment: dev`. Add the secrets `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID`; no client secret. The policy values, and the error you get without a matching policy, are in [auth](../auth/README.md#workload-identity-federation-github-actions-without-a-stored-secret).

## 10. Check it worked
`bundle run hello` ends with `App started successfully` and prints the URL. Read the state from the CLI:
```bash
databricks apps get <app-name>
databricks apps logs <app-name>
databricks apps list-deployments <app-name>
```
`apps get` returns `app_status` `RUNNING` and `compute_status` `ACTIVE`. `apps logs` shows what the app printed, and `list-deployments` shows each deployment with its state.

## 11. Update and destroy
Change the code or the YAML and deploy again. A code change goes live with `bundle run`. Remove everything with:
```bash
databricks bundle destroy --auto-approve
```
Destroy deletes the app, even while it runs, and the uploaded files. The app is removed in the background. `bundle validate` leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` ([commands](../core/commands.md#validate-creates-a-folder)).

## 12. Errors we hit
- An app name with uppercase letters or underscores:
  ```
  Error: cannot create resources.apps.<key>: App name must contain only lowercase letters, numbers, and dashes. Supplied app name: <name> (400 INVALID_PARAMETER_VALUE)
  ```
  Fix: use lowercase letters, numbers and dashes. `bundle validate` does not catch it.
- An app name that is too long:
  ```
  Error: cannot create resources.apps.<key>: App name must be between 2 and 30 characters. Supplied app name: <name> (400 INVALID_PARAMETER_VALUE)
  ```
  Fix: shorten the name, and keep the suffix short.
- Two apps with the same source folder:
  ```
  Error: Duplicate app source code path
  ```
  Fix: give each app its own `source_code_path`, a copy of the folder if the code is the same.
- Both a source folder and a Git source:
  ```
  Error: Both source_code_path and git_source fields are set
  ```
  Fix: keep one of them.
- A source folder that does not exist:
  ```
  Error: stat missing: no such file or directory
  ```
  Fix: the path is relative to the resource file, so use `../src/<folder>` from `resources/`.
- A deploy right after a destroy:
  ```
  Error: cannot create resources.apps.<key>: Failed to create app <name>. An app with the same name already exists. (409 ALREADY_EXISTS)
  ```
  Fix: wait until `databricks apps list` no longer shows the app. The same error appears when you deploy a bundle for an app that exists but is not bound ([existing resources](../core/existing-resources.md)).
- `Error: invalid permission level: CAN_USE, allowed values: [CAN_MANAGE, CAN_VIEW, CAN_RUN]` for a top-level `permissions` entry. Fix: use `CAN_VIEW` at the top level, which becomes `CAN_USE` on apps, or set `CAN_USE` on each app.
- Generated YAML that deploys nothing: `Warning: Generated configuration is not included in the bundle`. Add `resources/*.yml` to `include`.
- `sync.exclude` patterns that match no file print `Warning: Pattern <name> does not match any files`. List only files that exist.
- `Error: no value assigned to required variable <name>` in the examples: set `catalog` and `schema` with `--var` or `BUNDLE_VAR_<name>`.

## 13. References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Manage Databricks apps using bundles](https://docs.databricks.com/dev-tools/bundles/apps-tutorial)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Databricks Apps](https://docs.databricks.com/dev-tools/databricks-apps/)
- [Apps resources](https://docs.databricks.com/dev-tools/databricks-apps/resources)
