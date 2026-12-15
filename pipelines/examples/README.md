# Pipelines examples

Tested with Databricks CLI 1.31.0.

One small pipeline per option from the [pipelines guide](../README.md). Deploy the whole bundle, run the pipeline you care about, then destroy it:

```bash
cd pipelines/examples
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
export BUNDLE_VAR_notify_email=<your address>
databricks bundle deploy
databricks fs cp orders.csv dbfs:/Volumes/workspace/<schema>/landing/orders.csv
databricks bundle run multi_source
databricks bundle destroy --auto-approve
```

- The `streaming` pipeline reads CSV files from the volume the bundle creates; upload a file with a header row such as `id,item` before you run it.
- The `failing_expectation` pipeline fails on purpose.
- Run pipelines one after another. Several serverless updates at once can hit the compute limit of the workspace.
- Targets: `dev` (default) and `prod_personal` (production mode, runs as you).
