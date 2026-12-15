# Python bundle

Tested with Databricks CLI 1.31.0.

The [jobs example](../../jobs/README.md) with the job defined in Python. The setup and the results are in [core/python.md](../../core/python.md).

```bash
python3.13 -m venv .venv && .venv/bin/pip install databricks-bundles
export BUNDLE_VAR_suffix=<suffix>
databricks bundle deploy --var catalog=<catalog> --var schema=<existing schema>
databricks bundle run daily_sales --var catalog=<catalog> --var schema=<existing schema>
databricks bundle destroy --var catalog=<catalog> --var schema=<existing schema> --auto-approve
```
