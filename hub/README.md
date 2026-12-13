# Hub bundle

Tested on Databricks on AWS, CLI 1.31.0.

A minimal bundle that shows the layout: `databricks.yml`, a `src/` folder and two targets.

## Files
- `databricks.yml`: bundle name, one variable, one job, and the `dev` and `prod` targets.
- `src/hello.py`: the notebook the job runs.

## Steps
1. Sign in (see `auth/u2m/README.md`). A bundle needs an authenticated workspace to validate and deploy.
2. `cd hub`
3. `databricks bundle validate -t dev`. Why: it checks the YAML and your access before anything is created.
4. `BUNDLE_VAR_suffix=<suffix> databricks bundle deploy -t dev`. Why: `dev` uses `mode: development`, which prefixes the job name with `[dev <you>]` and pauses schedules, so tests do not collide.
5. `databricks bundle run hello -t dev`
6. `databricks bundle destroy -t dev --auto-approve`

## Cleanup
`databricks bundle validate` creates an empty folder at `/Workspace/Users/<you>/.bundle/<bundle-name>` in the workspace (seen with CLI v1.31.0; the docs do not mention it). `bundle destroy` removes it only if you deployed first. If you only validated, delete the folder yourself:
`databricks workspace delete --recursive /Workspace/Users/<you>/.bundle/<bundle-name>`

The `prod` target uses `mode: production`, which requires `run_as` and `permissions`. Replace `<your-user-name>` before you validate it. See [deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes).
