# Variables, substitutions, targets and modes

Tested with Databricks CLI 1.31.0.



## Variables
- Declare under `variables:` with an optional `default` and `description`. A variable without a default must be set at run time ([variables page](https://docs.databricks.com/dev-tools/bundles/variables)).
- Use `${var.<name>}` anywhere in the configuration (tested: job, pipeline, dashboard and app names).
- Set a value with `--var="<key>=<value>"`, with an environment variable `BUNDLE_VAR_<name>`, or in `.databricks/bundle/<target>/variable-overrides.json` ([variables page](https://docs.databricks.com/dev-tools/bundles/variables)).
- Tested: `BUNDLE_VAR_suffix` set the name suffix in every project. `BUNDLE_VAR_catalog` and `BUNDLE_VAR_schema`, left over in a shell from an earlier project, replaced the pipeline's defaults without any warning.
- Lookups: `lookup.warehouse: <name>` resolved a SQL warehouse ID (tested in the dashboards project).
- `${var.suffix}` inside `workspace.root_path` resolved on CLI v1.31.0 (tested). The variables page only shows bundle, target and user name substitutions in `root_path` (disagreement between the docs and the test).

## Targets
- `targets.<name>` overrides top-level settings for one environment. `default: true` picks the target when `-t` is omitted (tested).
- `workspace.root_path` sets where files and state live (tested).

## Modes
- `development`: prefixes names with `[dev <short name>]` for jobs, pipelines and dashboards, and pauses schedules (tested). Apps were not prefixed (tested), although the [deployment modes page](https://docs.databricks.com/dev-tools/bundles/deployment-modes) says the prefix applies to all resources not deployed as files or notebooks (disagreement, see [apps](../apps/README.md)).
- `production`: expects `run_as` and `permissions`. Validating `prod` without `workspace.root_path` returned a recommendation to set it (tested). The page also says production mode validates that `artifact_path`, `file_path`, `root_path` or `state_path` are not overridden to a specific user. A `prod` target with `root_path: /Workspace/Users/<your-user-name>/...` still returned `Validation OK!` on CLI v1.31.0 (disagreement between the page and the test; deploy was not run). See [deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes).
- Presets override mode defaults ([presets](https://docs.databricks.com/dev-tools/bundles/deployment-modes)).

## Two traps in your shell
Both were hit while building this repository. Check them before every test.

### An exported token overrides your OAuth login
- Symptom: `databricks auth describe` says `Authenticated with: pat` although you ran `databricks auth login`. A "U2M" test then runs on the token.
- Why: `DATABRICKS_HOST` and `DATABRICKS_TOKEN` in the environment take priority over a profile (observed on CLI v1.31.0).
- Check: `env | grep -E '^DATABRICKS_'` and `databricks auth describe`.
- Fix: `unset DATABRICKS_TOKEN DATABRICKS_HOST` and set `DATABRICKS_CONFIG_PROFILE=<profile>`. Then `auth describe` must say `databricks-cli`.

### BUNDLE_VAR_* overrides the defaults in databricks.yml
- Symptom: a deploy writes to another catalog or schema than the file says. A pipeline with `catalog` and `schema` variables wrote its materialized view to leftover values.
- Why: `BUNDLE_VAR_<name>` environment variables set variables and win over `default` ([variables page](https://docs.databricks.com/dev-tools/bundles/variables)). The CLI prints no warning.
- Check: `env | grep '^BUNDLE_VAR_'` and `databricks bundle validate -o json`, then read the resolved values.
- Fix: unset every `BUNDLE_VAR_*` you did not set for this run.

A clean test prefix: `env -u DATABRICKS_TOKEN -u DATABRICKS_HOST DATABRICKS_CONFIG_PROFILE=<profile> databricks ...`.
