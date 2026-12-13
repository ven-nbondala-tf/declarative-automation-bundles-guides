# Variables, substitutions, targets and modes

CLI version tested: v1.31.0.

## Variables
- Declare under `variables:` with an optional `default` and `description`. A variable without a default must be set at run time ([variables page](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)).
- Use `${var.<name>}` anywhere in the configuration (tested: job, pipeline, dashboard and app names).
- Set a value with `--var="<key>=<value>"`, with an environment variable `BUNDLE_VAR_<name>`, or in `.databricks/bundle/<target>/variable-overrides.json` ([variables page](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)).
- Tested: `BUNDLE_VAR_suffix` set the name suffix in every project. `BUNDLE_VAR_catalog` and `BUNDLE_VAR_schema`, left over in a shell from an earlier project, replaced the pipeline's defaults without any warning.
- Lookups: `lookup.warehouse: <name>` resolved a SQL warehouse ID (tested in the dashboards project).
- `${var.suffix}` inside `workspace.root_path` resolved on CLI v1.31.0 (tested). The variables page only shows bundle, target and user name substitutions in `root_path` (disagreement between the docs and the test).

## Targets
- `targets.<name>` overrides top-level settings for one environment. `default: true` picks the target when `-t` is omitted (tested).
- `workspace.root_path` sets where files and state live (tested).

## Modes
- `development`: prefixes names with `[dev <short name>]` for jobs, pipelines and dashboards, and pauses schedules (tested). Apps were not prefixed (tested).
- `production`: expects `run_as` and `permissions`. Validating `prod` without `workspace.root_path` returned a recommendation to set it (tested). See [deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes).
- Presets override mode defaults. Not tested.
