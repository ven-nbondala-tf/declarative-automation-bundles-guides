# Dashboards: Declarative Automation Bundles

Tested with Databricks CLI 1.31.0.

This is the complete guide to AI/BI dashboards in a bundle (formerly Databricks Asset Bundles). It starts with one dashboard you can deploy as it is, then covers the options worth knowing, each with YAML, why you would use it and a link to the documentation. Every field the resource accepts is in [REFERENCE.md](REFERENCE.md).

## 1. What it deploys
The main bundle in this folder creates one AI/BI dashboard from a `.lvdash.json` file. It has one dataset and one table widget, runs on a SQL warehouse that the bundle looks up by name, and needs no table, catalog or schema. `bundle deploy` also publishes the dashboard, and `bundle destroy` moves it to the workspace trash.

The bundle in [examples/](examples/README.md) holds one dashboard per option below, so each option can be deployed and opened on its own.

## 2. Prerequisites
- Databricks CLI 1.31.0, signed in with `databricks auth login` ([auth](../auth/README.md)).
- A SQL warehouse. The bundle looks one up by name, `Serverless Starter Warehouse`. Change the `lookup` in `databricks.yml` to your warehouse name, or set `warehouse_id` directly.
- Permission to create dashboards, and `CAN_USE` on the warehouse.
- For the examples: `USE CATALOG` and `USE SCHEMA` on the schema that holds the orders table, and `SELECT` on the table.
- A clean shell: no `DATABRICKS_TOKEN`, `DATABRICKS_HOST` or `BUNDLE_VAR_*` left over ([why](../core/variables-and-targets.md#two-traps-in-your-shell)).

## 3. Folder layout
```
dashboards/
├── databricks.yml            bundle name, variables, include, sync, targets
├── resources/overview.yml    the dashboard
├── src/overview.lvdash.json  dataset and page definition
├── examples/                 one dashboard per option, its own bundle
├── REFERENCE.md              every field, generated
└── tested-fields.txt         fields we tested, read by the generator
```

## 4. databricks.yml explained line by line
```yaml
# Dashboards: one AI/BI dashboard from a .lvdash.json file, bound to a SQL warehouse.
bundle:
  name: dab-dashboards

variables:
  suffix:
    description: Short unique text added to names so repeated runs do not collide.
    default: demo
  warehouse_id:
    description: SQL warehouse the dashboard runs on, looked up by name.
    lookup:
      warehouse: Serverless Starter Warehouse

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
`bundle.name` identifies the bundle in the workspace. `variables.suffix` makes the deployed name unique, so repeated runs never collide. `variables.warehouse_id` resolves a warehouse name to its ID when you validate or deploy. `include` pulls in the resource files. `sync.exclude` keeps documentation out of the upload. The `dev` target uses development mode and a root path that carries the suffix.

`resources/overview.yml`:
```yaml
resources:
  dashboards:
    overview:
      display_name: dab-dashboards-${var.suffix}
      file_path: ../src/overview.lvdash.json
      warehouse_id: ${var.warehouse_id}
```
`display_name` is the name in the workspace. `file_path` points to the dashboard file, relative to the resource file. `warehouse_id` is the warehouse the dashboard runs its queries on, and it is required.

## 5. Options you need most often
Blocks under a heading marked "(tested)" are copied from [examples/](examples/), where they were deployed on CLI 1.31.0. The other blocks come from the linked documentation. The examples read a small table, `dab_dash_orders`, that [examples/README.md](examples/README.md) creates.

### Dashboard from a file (tested)
Someone on your team builds a dashboard in the UI and you want it in Git. Export it as a `.lvdash.json` file, keep that file next to the bundle and point `file_path` at it. The file holds the datasets, pages and widgets. To get the file from an existing dashboard, use `databricks bundle generate dashboard` (see Existing dashboards below).
```yaml
resources:
  dashboards:
    sales_from_file:
      display_name: dab-dashboards-sales-${var.suffix}
      file_path: ../src/sales.lvdash.json
      warehouse_id: ${var.warehouse_id}
      dataset_catalog: ${var.catalog}
      dataset_schema: ${var.schema}
```
Editing the file and running `bundle deploy` again showed `1 changed` in the plan and updated the same dashboard. A deploy with no change showed `2 unchanged`.

### Dashboard defined inline (tested)
A small dashboard is easier to review as one YAML file than as a JSON export. `serialized_dashboard` takes the same JSON as a string. Bundle variables are replaced inside it, so the query can use `${var.catalog}`.
```yaml
resources:
  dashboards:
    sales_inline:
      display_name: dab-dashboards-inline-${var.suffix}
      warehouse_id: ${var.warehouse_id}
      serialized_dashboard: |
        {
          "datasets": [{"name": "orders", "displayName": "Orders", "queryLines": ["SELECT * FROM ${var.catalog}.${var.schema}.dab_dash_orders"]}],
          "pages": [ ... ]
        }
```
The deployed dashboard held the query with the catalog and schema filled in. Set either `file_path` or `serialized_dashboard`, not both (see Errors we hit).

### Default catalog and schema for the datasets (tested)
The same dashboard has to read dev data in dev and production data in production. Write the dataset queries with bare table names, such as `FROM dab_dash_orders`, and set `dataset_catalog` and `dataset_schema` per target ([dashboard resource](https://docs.databricks.com/dev-tools/bundles/resources)):
```yaml
      dataset_catalog: ${var.catalog}
      dataset_schema: ${var.schema}
```
The deployed dashboard showed the dataset with `catalog` and `schema` set to those values. The docs say these fields override the catalog and schema in each dataset definition.

### Warehouse by name or by ID (tested)
Warehouse IDs differ per workspace, so the repository should hold a name. A variable with `lookup.warehouse` resolves the name when you validate or deploy:
```yaml
variables:
  warehouse_id:
    lookup:
      warehouse: <warehouse-name>
```
A warehouse ID that does not exist passes `bundle validate` and fails at deploy (see Errors we hit).

### Publishing and embedded credentials (tested)
A dashboard that only you can see is not much use to your team. `bundle deploy` creates the draft and publishes it, with the same warehouse. The published dashboard uses each viewer's own credentials. `embed_credentials: true` publishes it with the credentials of the person who deploys, so viewers can open it without access to the tables.
```yaml
resources:
  dashboards:
    sales_embedded:
      display_name: dab-dashboards-embedded-${var.suffix}
      file_path: ../src/sales.lvdash.json
      warehouse_id: ${var.warehouse_id}
      embed_credentials: true
```
`databricks lakeview get-published <dashboard-id>` showed `embed_credentials` as `true` for this dashboard and `false` for the others. If you publish a dashboard by hand with `databricks lakeview publish <dashboard-id> --embed-credentials`, the next `bundle deploy` plans a change and sets it back to `false`. Set `embed_credentials` in the bundle instead.

### A folder for the dashboard (tested)
Dashboards should sit in a team folder, not in the bundle's upload folder. By default a bundle puts the dashboard in `<root_path>/resources`. `parent_path` chooses another folder.
```yaml
resources:
  dashboards:
    sales_in_folder:
      display_name: dab-dashboards-folder-${var.suffix}
      file_path: ../src/sales.lvdash.json
      warehouse_id: ${var.warehouse_id}
      parent_path: /Workspace/Users/${workspace.current_user.userName}/dab-dashboards-${var.suffix}
```
A folder that does not exist yet is created at deploy. `bundle destroy` moves the dashboard to the trash and leaves the folder, so delete it yourself with `databricks workspace delete --recursive <folder>`.

### Several dashboards in one bundle (tested)
A team owns a set of dashboards for one subject. Each dashboard is its own key under `dashboards`, in one file or in several included files. One deploy created four dashboards from three resource files and reported `4 created`.

### Development and production mode (tested)
In development mode the name gets the prefix `[dev <short name>]`, so test copies never look like the real dashboard. Production mode keeps the name as written. Both are tested on the same bundle:
```yaml
targets:
  dev:
    mode: development
    default: true
  prod_personal:
    mode: production
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
```
The `prod_personal` deploy created the dashboards with the plain name, and the permissions API showed the deploying user as `CAN_MANAGE`. The deployment modes are described on the [deployment modes page](https://docs.databricks.com/dev-tools/bundles/deployment-modes).

### Edits in the UI are overwritten (tested)
A colleague renames the dashboard in the UI and the bundle later puts the name back. A deploy writes the dashboard from the bundle. After a change through the API, `bundle plan` showed `update dashboards.sales_from_file`, and the deploy set the display name back. Make changes in the bundle files, or export the changed dashboard again with `bundle generate dashboard`.

### Existing dashboards: generate and bind (tested)
Someone already built the dashboard in the UI and you want the bundle to manage it. `bundle generate dashboard --existing-id <dashboard-id>` writes the YAML and the `.lvdash.json` file:
```bash
databricks bundle generate dashboard --existing-id <dashboard-id>
```
It created `src/<name>.lvdash.json` and `resources/<name>.dashboard.yml`, and printed a warning that the new file is not matched by any pattern in `include`. Add `resources/*.yml` to `include`, or nothing is deployed. Without a bind, a deploy created a second dashboard with a new ID.

To let the bundle manage the existing dashboard instead, bind it:
```bash
databricks bundle deployment bind <resource-key> <dashboard-id> --auto-approve
```
Then run `bundle plan` before you deploy. The plan showed `recreate dashboards.<key>`, and a deploy stopped with `Error: the deployment requires destructive actions, but the current console does not support prompting.` The cause is the folder: the existing dashboard is in another folder than the bundle's. Set `parent_path` to the folder of the existing dashboard and the plan became `update`, with the same dashboard ID. In development mode the display name gets the `[dev <short name>]` prefix. After `bundle deployment unbind <resource-key>`, `bundle destroy` deleted nothing and the dashboard stayed active. See [existing resources](../core/existing-resources.md).

### Protect a dashboard from destroy (tested)
A dashboard that other teams depend on should survive a careless `bundle destroy`. `lifecycle.prevent_destroy` stops any plan that deletes or recreates it:
```yaml
resources:
  dashboards:
    protected:
      lifecycle:
        prevent_destroy: true
```
`bundle destroy` failed with the message in Errors we hit. Set the value to `false`, deploy, then destroy.

### Destroy moves the dashboard to the trash (tested)
After `bundle destroy`, `databricks lakeview get <dashboard-id>` returned `lifecycle_state: TRASHED` with a `parent_path` under the user's trash folder. A deploy of a dashboard with the same name after a destroy created a new dashboard without an error.

### Other settings from the documentation
- `lifecycle.depends_on`: orders resources when one dashboard must be deployed before another ([dashboard resource](https://docs.databricks.com/dev-tools/bundles/resources)).
- Fields the workspace sets, which you do not write: `dashboard_id`, `create_time`, `update_time`, `etag`, `path` and `lifecycle_state`.
- `bundle generate dashboard --watch` keeps the local file in sync with the dashboard while you edit it in the UI ([bundle commands](https://docs.databricks.com/dev-tools/cli/bundle-commands)).

## 6. Permissions for this object
Dashboard levels from the [permissions page](https://docs.databricks.com/dev-tools/bundles/permissions): `CAN_EDIT`, `CAN_MANAGE`, `CAN_RUN`, `CAN_READ`. Tested with two test service principals that have no credentials ([experiments/permissions-test](../experiments/permissions-test/README.md)).

Per-dashboard permissions (tested):
```yaml
resources:
  dashboards:
    read_ds:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_READ
    run_ds:
      permissions:
        - service_principal_name: ${var.sp_b}
          level: CAN_RUN
```
The permissions API showed `CAN_READ`, `CAN_RUN`, `CAN_EDIT` and `CAN_MANAGE` on the four dashboards, one level each, as set.

Top-level permissions (tested): a top-level entry applies to dashboards that do not set the same principal. Each level appeared on a dashboard without its own entry like this:

| Top-level level | On a dashboard without its own entry |
|---|---|
| `CAN_VIEW` | direct `CAN_READ`, plus an inherited `CAN_READ` |
| `CAN_RUN` | an inherited `CAN_RUN` only |
| `CAN_MANAGE` | direct `CAN_MANAGE`, plus an inherited `CAN_MANAGE` |

A dashboard with its own `CAN_READ` entry kept it, and the higher top-level level appeared next to it as an inherited entry, so the principal gets the higher access.

Owner (tested): the deploying user shows `CAN_MANAGE`, and `admins` shows an inherited `CAN_MANAGE`.

## 7. Deploy from your machine
```bash
cd dashboards
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate
databricks bundle plan
databricks bundle deploy
databricks bundle summary
```
Why: validate checks the YAML and your access, plan shows what deploy will change, deploy creates and publishes the dashboard, summary prints its name and URL.

## 8. Deploy from GitHub with OAuth machine-to-machine
Workflow: `.github/workflows/dashboards-oauth-m2m.yml`. It runs on `workflow_dispatch` only, with `contents: read`, one deploy at a time, and always ends with destroy. Add the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET`. The bundle needs no catalog or schema. The service principal needs `CAN_USE` on the warehouse the lookup names. Setup of the service principal: [auth](../auth/README.md).
Result (tested): the workflow ran validate, deploy, summary and destroy, all four steps succeeded, and destroy deleted the dashboard.

### Smallest tested scopes for this bundle
Tested in the [scope test](../experiments/scope-test/README.md) workflow, with an all-apis secret and these scopes in the profile. The dashboard bundle has no run step, because deploy publishes the dashboard.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `workspace,dashboards,sql` | OK | OK | n/a | OK |

`workspace` is needed first, because validate reads workspace files. `all-apis` works for every bundle and is the simple fallback. Profile setup is in [auth](../auth/README.md#scopes-for-bundle-deploys-tested).

## 9. Deploy from GitHub with workload identity federation
Databricks documents this as [OAuth token federation for GitHub Actions](https://docs.databricks.com/dev-tools/auth/provider-github): the CLI fetches a GitHub token and exchanges it for a Databricks token, so no Databricks secret is stored. A federation policy on the service principal must match the token's issuer, subject and audience. Workflow: `.github/workflows/dashboards-workload-identity.yml`, with `id-token: write` and `environment: dev`. Add the secrets `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID`; no client secret. The federated identity needs the same warehouse permission as above. The policy values, and the error you get without a matching policy, are in [auth](../auth/README.md#workload-identity-federation-github-actions-without-a-stored-secret).

## 10. Check it worked
`bundle summary` prints the dashboard name and URL. Open the URL, or read the dashboard from the CLI:
```bash
databricks lakeview get <dashboard-id>
databricks lakeview get-published <dashboard-id>
```
`get` returns `lifecycle_state: ACTIVE` and the datasets and pages under `serialized_dashboard`. `get-published` returns the published dashboard with its warehouse and `embed_credentials`.

## 11. Update and destroy
Change the YAML or the JSON and deploy again; the plan shows `update`. Remove everything with:
```bash
databricks bundle destroy --auto-approve
```
Destroy moves the dashboard to the trash and deletes the uploaded files. `bundle validate` leaves an empty `/Workspace/Users/<you>/.bundle/<bundle-name>` folder; delete it with `databricks workspace delete --recursive <path>` ([commands](../core/commands.md#validate-creates-a-folder)).

## 12. Errors we hit
- Both content fields set:
  ```
  Error: both file_path and serialized_dashboard are set; specify only one
  ```
  Fix: keep one of them.
- A file that does not exist:
  ```
  Error: failed to read serialized dashboard from file_path src/missing.lvdash.json: open src/missing.lvdash.json: no such file or directory
  ```
  Fix: the path is relative to the resource file, so use `../src/<name>.lvdash.json` from `resources/`.
- No warehouse:
  ```
  Error: dashboard warehouse_id is required
  ```
  Fix: set `warehouse_id`, directly or with a lookup variable.
- A warehouse ID that does not exist passes `bundle validate` and fails at deploy:
  ```
  Error: cannot create resources.dashboards.<key>: [Request Validation] invalid warehouse ID [<id>] (400 INVALID_PARAMETER_VALUE)
  ```
  Fix: use a warehouse ID from `databricks warehouses list`, or a name lookup.
- Content that is not valid dashboard JSON passes `bundle validate` and fails at deploy:
  ```
  Error: cannot create resources.dashboards.<key>: failed to parse serialized dashboard (400 INVALID_PARAMETER_VALUE)
  ```
  Fix: export the dashboard again, or check the JSON.
- A dashboard with neither `file_path` nor `serialized_dashboard` deploys as an empty dashboard. Check the file path if a dashboard comes out blank.
- `prevent_destroy` stopped a destroy:
  ```
  Error: resources.dashboards.<key> has lifecycle.prevent_destroy set, but the plan calls for this resource to be recreated or destroyed. To avoid this error, disable lifecycle.prevent_destroy for resources.dashboards.<key>
  ```
  Fix: set `prevent_destroy: false`, deploy, then destroy.
- A bound dashboard stops the deploy:
  ```
  Error: the deployment requires destructive actions, but the current console does not support prompting.
  ```
  Fix: run `bundle plan`; if it says `recreate`, set `parent_path` to the existing folder of the dashboard.
- Generated YAML that deploys nothing: `Warning: Generated configuration is not included in the bundle`. Add `resources/*.yml` to `include`.
- `Error: no value assigned to required variable <name>` in the examples: set `catalog` and `schema` with `--var` or `BUNDLE_VAR_<name>`.
- `sync.exclude` patterns that match no file print `Warning: Pattern <name> does not match any files`. List only files that exist.

## 13. References
- [Declarative Automation Bundles](https://docs.databricks.com/dev-tools/bundles/index)
- [Resources reference](https://docs.databricks.com/dev-tools/bundles/resources)
- [Bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions)
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Bundle commands](https://docs.databricks.com/dev-tools/cli/bundle-commands)
- [AI/BI dashboards](https://docs.databricks.com/dashboards/)
