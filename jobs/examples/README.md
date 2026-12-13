# Jobs examples

Tested with Databricks CLI 1.31.0.

One small job per option from the [jobs guide](../README.md). Deploy the whole bundle, run the job you care about, then destroy it:

```bash
cd jobs/examples
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
databricks bundle deploy
databricks bundle run task_types
databricks bundle destroy --auto-approve
```

Set `BUNDLE_VAR_notify_email` to your address if you want failure emails. The `reliability` job fails on purpose.
