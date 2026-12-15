# Scope test

Tested with Databricks CLI 1.31.0.

Question: which OAuth scopes does a service principal secret need to deploy a bundle?

## Answer
- A secret limited to `workspace,jobs` validates, deploys, runs and destroys a one-job bundle.
- `workspace` is the scope that `bundle validate` needs first. Without it, validate fails with `Provided OAuth token does not have required scopes: workspace` (403).
- On top of `workspace`, each resource type needs its own scope, for example `jobs` for a job bundle.
- A secret created with scopes carries a limit, but the client still asks for scopes when it signs in, and by default it asks for `all-apis`. If the request goes beyond what the secret allows, sign-in fails. That's why a secret limited to `jobs` failed with the default setup. The profile that sets the scopes needs `auth_type = oauth-m2m`.
- `all-apis` works for every bundle and is the simple fallback.

## Setup
- One service principal. Scopes are requested by the profile, so the same secret is used with different profiles.
- The workflow `.github/workflows/scope-test.yml` deploys the same one-job bundle (this folder) once per leg, one after another, and always destroys. A last `cleanup` job removes anything left with the run's suffix, by name only.
- Each leg prints only whether `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET` are set, and their length.
- GitHub secrets: `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET_ALL_APIS` and `DATABRICKS_CLIENT_SECRET_WORKSPACE_JOBS` (a secret limited to the scopes `workspace,jobs`).

## The runs, in order

### Run 1: the CLI requested its default scope
| Secret | validate | deploy | run | destroy |
|---|---|---|---|---|
| all-apis | OK | created the job | `TERMINATED SUCCESS` | 1 deleted |
| jobs | failed | not reached | not reached | failed |
| jobs + sql | failed | not reached | not reached | failed |

Error for both scoped secrets:
```
Error: failed during request visitor: default auth: cannot configure default credentials
```
All three secrets were set, with the same length, so the failure is not a missing value. What the source says:
- The Databricks SDK requests the scope `all-apis` unless told otherwise (`config/config.go`, `var defaultScopes = []string{"all-apis"}`, and the field comment "If Scopes is nil or empty, the default ["all-apis"] scope will be used").
- The default request therefore asks for `all-apis`, which a secret limited to `jobs` or `jobs,sql` does not carry. The first run's two scoped secrets failed on their first call. The later runs show the same kind of enforcement: a token limited to `jobs` is accepted, but the workspace file calls are refused.
- The SDK has a `Scopes` setting. Its own comment says it is experimental, may change or be removed, and "You cannot set Scopes via environment variables."
- The CLI saves scopes in a profile: `databricks auth login --scopes jobs,pipelines,clusters` writes `scopes = jobs,pipelines,clusters` ([CLI acceptance test](https://github.com/databricks/cli/blob/main/acceptance/cmd/auth/login/with-scopes/out.databrickscfg)).
- The bundle `workspace` settings have no `scopes` key.


### Run 2: a profile without `auth_type`
A profile with only `host`, `client_id` and `scopes`, plus the client ID and secret in the environment, fails on every command, for every secret:
```
Error: failed during request visitor: default auth: cannot configure default credentials, please check https://docs.databricks.com/en/dev-tools/auth.html#databricks-client-unified-authentication to configure credentials for your preferred authentication method. Config: host=<host>, account_id=<account-id>, workspace_id=<workspace-id>, profile=scoped, client_id=<client-id>, client_secret=***. Env: DATABRICKS_HOST, DATABRICKS_CONFIG_PROFILE, DATABRICKS_CLIENT_ID, DATABRICKS_CLIENT_SECRET
```
Adding `auth_type = oauth-m2m` to the profile fixes it. A secret that is not valid for the client ID fails differently: `error getting token: ... {"error":"invalid_client", ... "error_description":"Client authentication failed"}`.

### Run 3: a profile per scope set
Each leg writes a profile with `host`, `client_id`, `auth_type = oauth-m2m` and `scopes`, and takes the client secret from `DATABRICKS_CLIENT_SECRET` in the environment.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `all-apis` | OK | created the job | `TERMINATED SUCCESS` | 1 deleted |
| `jobs` | failed | not reached | not reached | failed |
| `jobs,sql` | failed | not reached | not reached | failed |

For `jobs` and `jobs,sql`, validate fails on its first workspace call, because validate reads workspace files:
```
Error: Provided OAuth token does not have required scopes: workspace [ReqId: <id>] (403 403)
API error_code: 403
```
Destroy fails the same way when it reads the saved state:
```
Error: reading resources.json: opening: Provided OAuth token does not have required scopes: workspace
Error: reading terraform.tfstate: opening: Provided OAuth token does not have required scopes: workspace
```
In the Actions log the scope name showed as `***` (see the last section). A local run with the same profile printed `workspace`.

### Run 4: one all-apis secret and four profile scope sets
Same secret, same bundle, one profile per leg. No leg printed `does not have required scopes`.

| Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|
| `workspace,jobs` | OK | OK | `TERMINATED SUCCESS` | OK |
| `workspace,jobs,identity` | OK | OK | `TERMINATED SUCCESS` | OK |
| `bundle,bundle-deployments,workspace,jobs` | OK | OK | `TERMINATED SUCCESS` | OK |
| `all-apis` (control) | OK | OK | `TERMINATED SUCCESS` | OK |

`workspace,jobs` is the smallest set that passed all four steps. `identity` and the two bundle scopes were not needed for this one-job bundle.

### Run 5: a secret limited to `workspace,jobs`
The secret was created for the service principal with the scopes `workspace` and `jobs` only (the secret create call takes a `scopes` list), and the profile requests the same scopes. The control uses an `all-apis` secret.

| Secret | validate | deploy | run | destroy |
|---|---|---|---|---|
| limited to `workspace,jobs` | OK | OK | `TERMINATED SUCCESS` | OK |
| `all-apis` (control) | OK | OK | `TERMINATED SUCCESS` | OK |

The log had no `does not have required scopes` line, and the scope names are readable now that catalog and schema are repository variables.

## Why the Actions log showed `***` instead of the scope name
GitHub masks the value of every secret in the log. The catalog name `workspace` was stored as a secret, so the runner replaced the lowercase word `workspace` everywhere, and the error read `required scopes: ***`. It also changed `workspace_id` to `***_id` in other messages. Lesson: do not store non-sensitive names as secrets. Catalog and schema names are repository variables (`vars.DATABRICKS_CATALOG`, `vars.DATABRICKS_SCHEMA`), so they are not masked, and the scope names stay readable in the log.
