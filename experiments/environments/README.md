# Environments test

Tested with Databricks CLI 1.31.0.

One bundle with `dev`, `staging` and `prod` targets, each with its own schema variable, schedule, root path and `run_as`. The write-up and the results are in [core/environments.md](../../core/environments.md).

Create the schemas `dev_env`, `staging_env` and `prod_env` in the catalog first. For `prod`, set `BUNDLE_VAR_run_as_sp` to the application ID of a service principal that has `USE CATALOG` and `USE SCHEMA`, and that your user may use ([permissions](../../core/permissions.md)).

```bash
export BUNDLE_VAR_suffix=<suffix>
databricks bundle deploy -t dev
databricks bundle run report -t dev
databricks bundle destroy -t dev --auto-approve
```
