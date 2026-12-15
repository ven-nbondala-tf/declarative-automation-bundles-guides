# Jobs examples

Tested with Databricks CLI 1.31.0.

One small job per option from the [jobs guide](../README.md). Deploy the whole bundle, run the job you care about, then destroy it:

```bash
cd jobs/examples
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
export BUNDLE_VAR_notify_email=<your address>
databricks bundle deploy
databricks bundle run task_types
databricks bundle destroy --auto-approve
```

- The `reliability` job fails on purpose.
- The `wheel` job needs the wheel built on deploy. Make `python -m build --wheel` work in your shell first: `python3 -m venv .venv && .venv/bin/pip install build`, then put `.venv/bin` first in `PATH`.
- Targets: `dev` (default), `prod` (runs as the service principal named `dab-jobs-examples-prod-sp`, which a variable lookup resolves to its application ID) and `prod_personal` (runs as you, for a quick test of production mode).
- Other jobs: `dependencies`, `performance`, `notifications`, and the trigger jobs, which deploy paused.
