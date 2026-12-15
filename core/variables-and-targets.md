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

## Every declared variable needs a value in every target (tested)
A variable with no default needs a value in each target you deploy, even when only one target uses it. Declared at the top level with no default, it stops validate in every other target:
```
Error: no value assigned to required variable run_as_sp. Variables are usually assigned in databricks.yml, and they can be overridden using "--var", the BUNDLE_VAR_run_as_sp environment variable, or .databricks/bundle/<target>/variable-overrides.json
```
Declaring the variable only inside one target does not help:
```
Error: failed to perform target override for target=prod: variable run_as_sp is not defined but is assigned a value
```
Give it a value in each target instead. For a `run_as` service principal that only prod uses, set a placeholder where it is unused and resolve the principal by name in prod with a lookup:
```yaml
variables:
  run_as_sp:
    description: Application ID of the service principal that runs prod. Set per target.

targets:
  dev:
    variables:
      run_as_sp: unused
  prod:
    variables:
      run_as_sp:
        lookup:
          service_principal: <service-principal-name>
    run_as:
      service_principal_name: ${var.run_as_sp}
```
The repository then holds a name, not an application ID, and a deploy to prod stops before anything is created if the principal is missing:
```
Error: failed to resolve service-principal: <service-principal-name>, err: service principal named "<service-principal-name>" does not exist
```
See [environments](environments.md#a-variable-that-only-prod-needs-tested) for the full bundle.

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
