# Apps examples

Tested with Databricks CLI 1.31.0.

One bundle with an app per option from the [apps guide](../README.md#5-options-you-need-most-often): an app with environment variables and resources, and an app that starts on deploy. Two more apps sit in `optional/` and are not part of the default deploy.

## Setup
The configured app reads one table through a resource. Create it once in a schema you own:
```sql
CREATE OR REPLACE TABLE <catalog>.<schema>.dab_app_orders AS SELECT 1 AS id;
```
The bundle looks up the SQL warehouse `Serverless Starter Warehouse` by name. Change the `lookup` in `databricks.yml` to a warehouse you can use.

## Deploy and run
```bash
cd apps/examples
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
databricks bundle deploy --var catalog=<catalog> --var schema=<schema>
databricks bundle run configured --var catalog=<catalog> --var schema=<schema>
databricks apps logs dab-apps-configured-<suffix>
```
The deploy creates both apps. `started` is running right after the deploy. `configured` stays stopped until `bundle run` starts it, which takes about two minutes. The last `settings:` line in the log shows the values the app read.

## The optional apps
- `optional/settings.yml`: `compute_size`, `user_api_scopes` and `thumbnail_path`.
- `optional/from_git.yml`: an app deployed from a Git repository. Replace `<org>/<repo>` with a repository that holds an app.

Add the file to `include` in `databricks.yml` to deploy it, for example `- optional/settings.yml`. Each app needs its own `source_code_path`, and a workspace limits how many apps it can hold, so destroy the default apps first if you hit the limit.

## Clean up
```bash
databricks bundle destroy --auto-approve --var catalog=<catalog> --var schema=<schema>
```
```sql
DROP TABLE <catalog>.<schema>.dab_app_orders;
```
Destroy removes the apps in the background. Wait until `databricks apps list` no longer shows them before you deploy an app with the same name.
