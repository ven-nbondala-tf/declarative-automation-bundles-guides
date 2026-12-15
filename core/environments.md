# Environments: dev, staging and prod in one bundle

Tested with Databricks CLI 1.31.0.

One bundle can deploy to several environments. Each environment is a target, and each target can set its own variables, schedule, `run_as` and root path. The bundle in [experiments/environments](../experiments/environments/databricks.yml) has three targets and one job.

## The bundle
```yaml
variables:
  suffix:
    default: demo
  catalog:
    default: workspace
  schema:
    description: Existing schema for the target. Each target sets its own value.
  run_as_sp:
    description: Application ID of the service principal that runs prod. Set per target.

targets:
  dev:
    mode: development
    default: true
    variables:
      schema: dev_env
      run_as_sp: unused
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/dev-${var.suffix}

  staging:
    mode: production
    variables:
      schema: staging_env
      run_as_sp: unused
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/staging-${var.suffix}
    run_as:
      user_name: ${workspace.current_user.userName}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
    resources:
      jobs:
        report:
          schedule:
            quartz_cron_expression: "0 0 5 * * ?"
            timezone_id: UTC
            pause_status: PAUSED

  prod:
    mode: production
    variables:
      schema: prod_env
      run_as_sp:
        lookup:
          service_principal: dab-environments-prod-sp
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/prod-${var.suffix}
    run_as:
      service_principal_name: ${var.run_as_sp}
    permissions:
      - user_name: ${workspace.current_user.userName}
        level: CAN_MANAGE
      - service_principal_name: ${var.run_as_sp}
        level: CAN_VIEW
    resources:
      jobs:
        report:
          schedule:
            quartz_cron_expression: "0 0 6 * * ?"
            timezone_id: UTC
            pause_status: UNPAUSED
```
The job is defined once in `resources/report.yml` and takes `catalog` and `schema` as parameters. A target can override any part of a resource under `targets.<name>.resources`, which is how staging and prod add a schedule that dev does not have ([deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes), [targets](https://docs.databricks.com/dev-tools/bundles/settings)).

## What each target did (tested)
| | dev | staging | prod |
|---|---|---|---|
| Mode | development | production | production |
| Job name | prefixed with `[dev <user>]` | unprefixed | unprefixed |
| Schema variable | `dev_env` | `staging_env` | `prod_env` |
| Schedule | none | `0 0 5 * * ?`, paused | `0 0 6 * * ?`, unpaused |
| Runs as | you | you | a service principal |
| Root path | its own folder | its own folder | its own folder |

All three targets were deployed with `bundle deploy -t <target>`, the job ran in each (`TERMINATED SUCCESS`), and each target was destroyed. The notebook printed the catalog and schema it received, so the per-target variables took effect.

Give each target its own `root_path`, so each environment keeps its own deployed files and state.

## A variable that only prod needs (tested)
Declaring `run_as_sp` with no default and giving it a value only in `targets.prod.variables` does not work in two ways:
- Dev and staging fail validation, because every declared variable needs a value in the target you select: `Error: no value assigned to required variable run_as_sp`.
- Declaring the variable only inside `targets.prod.variables` fails: `failed to perform target override for target=prod: variable run_as_sp is not defined but is assigned a value`.

The pattern used above works: declare the variable at the top level with no default, set a placeholder in the targets that do not use it, and resolve it in prod with a lookup by name. All three targets validate. With the principal missing, prod stops before anything deploys:
```
Error: failed to resolve service-principal: dab-environments-prod-sp, err: service principal named "dab-environments-prod-sp" does not exist
```
With the principal present, prod validated and deployed, and the job's `run_as` was that principal. The repository holds a name, not an application ID. There is no empty default, so a missing production value cannot deploy silently.

## Prepare the production service principal (tested)
The first production run as a test service principal failed in two ways before it passed:
- With no grants it failed with `PERMISSION_DENIED: Principal '<name>' does not have BROWSE on Catalog '<catalog>'`. Grant `USE CATALOG` on the catalog and `USE SCHEMA` on the schema the job reads or writes. After those two grants the run ended `TERMINATED SUCCESS`.
- Before it could run at all, the principal needed workspace access (see [troubleshooting](troubleshooting.md)).

Your deploying user also needs the Service Principal User role on it ([permissions](permissions.md#run_as-a-service-principal-the-403-and-the-fix)).

## Promotion flow
The usual flow is: validate on every pull request, deploy to dev from the branch, and deploy to prod when the change merges, with a person approving the production deploy. GitHub supports the approval step with an environment that has required reviewers ([deployment environments](https://docs.github.com/actions/deployment/targeting-different-environments/using-environments-for-deployment)). The job that targets the environment pauses until a reviewer approves.

```yaml
name: promote
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  validate:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    env:
      DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
      DATABRICKS_CLIENT_SECRET: ${{ secrets.DATABRICKS_CLIENT_SECRET }}
    steps:
      - uses: actions/checkout@<sha>
      - uses: databricks/setup-cli@<sha>
      - run: databricks bundle validate -t staging

  deploy-prod:
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: prod        # configure required reviewers on this environment
    env:
      DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
      DATABRICKS_CLIENT_SECRET: ${{ secrets.DATABRICKS_CLIENT_SECRET }}
    steps:
      - uses: actions/checkout@<sha>
      - uses: databricks/setup-cli@<sha>
      - run: databricks bundle deploy -t prod
```
Pin the two actions to commit SHAs as the workflows in this repository do. A deploy to dev from a branch follows the same pattern with `-t dev` and a dev environment.

## References
- [Deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes)
- [Bundle settings and targets](https://docs.databricks.com/dev-tools/bundles/settings)
- [Bundles in CI/CD](https://docs.databricks.com/dev-tools/bundles/ci-cd)
- [Roles for managing service principals](https://docs.databricks.com/security/auth/access-control/service-principal-acl)
