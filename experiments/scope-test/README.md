# Scope test

Tested with Databricks CLI 1.31.0.

Question: which OAuth scopes does a service principal secret need to deploy a bundle?

## Setup
- One service principal, three secrets: all-apis, jobs only, and jobs plus sql.
- The workflow `.github/workflows/scope-test.yml` deploys the same one-job bundle (this folder) once per secret, one after another, and always destroys. A last `cleanup` job removes anything left with the run's suffix, by name only.
- Each leg prints only whether `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET` are set, and their length.
- GitHub secrets: `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, and one secret per scope set (`DATABRICKS_CLIENT_SECRET_ALL_APIS`, `DATABRICKS_CLIENT_SECRET_JOBS`, `DATABRICKS_CLIENT_SECRET_JOBS_SQL`).

## Result of the first run (the CLI requested its default scope)
| Secret | validate | deploy | run | destroy |
|---|---|---|---|---|
| all-apis | OK | created the job | `TERMINATED SUCCESS` | 1 deleted |
| jobs | failed | not reached | not reached | failed |
| jobs + sql | failed | not reached | not reached | failed |

Error for both scoped secrets:
```
Error: failed during request visitor: default auth: cannot configure default credentials
```
All three secrets were set, with the same length, so the failure is not a missing value.

## Cause we found in the source
- The Databricks SDK requests the scope `all-apis` unless told otherwise (`config/config.go`, `var defaultScopes = []string{"all-apis"}`, and the field comment "If Scopes is nil or empty, the default ["all-apis"] scope will be used").
- A secret that does not carry `all-apis` cannot be exchanged for an `all-apis` token. That matches the failure; it is the likely cause and is being confirmed by the second run.
- The SDK has a `Scopes` setting. Its own comment says it is experimental, may change or be removed, and "You cannot set Scopes via environment variables."
- The CLI saves scopes in a profile: `databricks auth login --scopes jobs,pipelines,clusters` writes `scopes = jobs,pipelines,clusters` ([CLI acceptance test](https://github.com/databricks/cli/blob/main/acceptance/cmd/auth/login/with-scopes/out.databrickscfg)).
- The bundle `workspace` settings have no `scopes` key.

## Second run
The workflow now writes a profile for each leg with `scopes = all-apis`, `jobs` or `jobs,sql`, and uses it with the secret in `DATABRICKS_CLIENT_SECRET`. Results go here after the run.
