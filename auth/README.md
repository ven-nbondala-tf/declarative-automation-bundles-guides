# Authentication

Tested with Databricks CLI 1.31.0.

| Type | Use it for | Status in this guide |
|---|---|---|
| OAuth user-to-machine (U2M) | Your own machine, attended | tested with the U2M profile |
| OAuth machine-to-machine (M2M) | CI with a stored secret | tested on GitHub Actions: a secret limited to `workspace` plus the object's scope works, `all-apis` is the simple fallback ([scope test](../experiments/scope-test/README.md)) |
| Workload identity federation | GitHub Actions without a stored secret | setup steps below |
| Personal access token | Older setups | documented only |

The bundle docs recommend U2M for attended work, and M2M first and a service principal token second for unattended work ([authentication for bundles](https://docs.databricks.com/dev-tools/bundles/authentication)).

## OAuth U2M: sign in on your machine
1. Install the Databricks CLI ([install guide](https://docs.databricks.com/dev-tools/cli/install)). Why: the CLI runs every bundle command.
2. `databricks auth login --host <workspace-url> --profile <profile>`. Why: it opens a browser, you approve, and the CLI saves a profile and short-lived tokens, so you store no secret.
3. `databricks auth profiles` and `databricks auth describe`. Why: the profile must be valid, and `auth describe` must say `databricks-cli`.
4. Run bundle commands with `-p <profile>` or `DATABRICKS_CONFIG_PROFILE=<profile>`.

## OAuth M2M: unattended with a service principal secret
1. Create a service principal for CI. Why: a machine identity keeps CI apart from a person.
2. Give it the entitlement `workspace-access`. Why: without it, the first call fails with `403 This API is disabled for users without the databricks-sql-access or workspace-access or workspace-consume entitlements` (tested).
3. Generate an OAuth secret and pick its scopes (`workspace` and `jobs` are enough for a one-job bundle) ([scoped OAuth secrets](https://docs.databricks.com/dev-tools/auth/oauth-m2m)). Why: the scopes decide what the secret can call. Use `workspace` plus the object's own scope, for example `workspace,jobs` for a job bundle (tested, see [Scopes](#scopes-for-bundle-deploys-tested) and the [scope test](../experiments/scope-test/README.md)). `all-apis` is the simple fallback that works for every bundle.
4. Store `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET` as GitHub secrets. Why: the CLI reads these three variables, and a secret is masked in logs, which a repository variable is not.
5. The workflow `jobs-oauth-m2m.yml` runs validate, deploy, run and destroy.

## Scopes for bundle deploys (tested)
A secret created with scopes carries a limit, but the client still asks for scopes when it signs in, and by default it asks for `all-apis`. If the request goes beyond what the secret allows, sign-in fails. That's why a secret limited to `jobs` failed with the default setup. A profile that sets the scopes needs `auth_type`:
```ini
[scoped]
host = <workspace-url>
client_id = <client-id>
auth_type = oauth-m2m
scopes = all-apis
```
Keep `DATABRICKS_CLIENT_SECRET` in the environment, not in the profile.

| Scopes | validate | deploy | run | destroy |
|---|---|---|---|---|
| `all-apis` | OK | OK | OK | OK |
| `jobs` | 403 | not reached | not reached | 403 |
| `jobs,sql` | 403 | not reached | not reached | 403 |
| `workspace,jobs` | OK | OK | OK | OK |
| secret limited to `workspace,jobs` | OK | OK | OK | OK |

`jobs` and `jobs,sql` fail at validate with `Provided OAuth token does not have required scopes` (403), because validate reads workspace files. The missing scope is `workspace`. In a GitHub Actions log the name showed as `***`, because the catalog name `workspace` was stored as a secret and GitHub masks every secret value. Store non-sensitive names such as catalog and schema as repository variables, not secrets. `workspace,jobs` is the smallest set that passed all four steps for a one-job bundle. Each resource type needs its own scope, for example `pipelines` for a pipeline bundle. Use `all-apis` if you do not want to maintain the list. Without `auth_type = oauth-m2m` the profile fails with `default auth: cannot configure default credentials`. Details and exact errors: [experiments/scope-test](../experiments/scope-test/README.md).

### Smallest tested scopes per bundle
Each row is one bundle deployed with these scopes in the profile (an all-apis secret, or for jobs also a secret limited to the same scopes). Every step passed, and the dashboards bundle has no run step.

| Bundle | Scopes in the profile | validate | deploy | run | destroy |
|---|---|---|---|---|---|
| [jobs](../jobs/README.md) | `workspace,jobs` | OK | OK | OK | OK |
| [pipelines](../pipelines/README.md) | `workspace,pipelines` | OK | OK | OK | OK |
| [dashboards](../dashboards/README.md) | `workspace,dashboards,sql` | OK | OK | n/a | OK |
| [apps](../apps/README.md) | `workspace,apps` | OK | OK | OK | OK |

## Workload identity federation: GitHub Actions without a stored secret
This section follows the Databricks documentation. Status labels, exactly as the docs give them: the [GitHub Actions page](https://docs.databricks.com/dev-tools/ci-cd/github) says "This feature is in Public Preview." The [general authentication page](https://docs.databricks.com/dev-tools/auth/) lists OAuth token federation as "Recommended" and shows no status label.

1. Create a service principal and note its numeric ID and client ID. Why: the federation policy attaches to it.
2. Create a federation policy: issuer `https://token.actions.githubusercontent.com`, an audience, and the exact subject ([GitHub federation page](https://docs.databricks.com/dev-tools/auth/provider-github)). Why: Databricks accepts only tokens whose subject and audience match exactly. The page gives the account ID as the default audience. In our workflow run the token had the audience `<workspace-url>/oidc/v1/token`, so copy the three values from the error message below if a run fails. Creating the policy is an account-level action: it needs the account console or an account admin.
3. Subject for an environment named `dev`, name-only form: `repo:<org>/<repo>:environment:dev`. Repositories created, renamed or transferred on or after July 15, 2026 use the numeric form `repo:<org>@<org-id>/<repo>@<repo-id>:environment:dev` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
4. Create the GitHub environment `dev`. Why: the subject names the environment, so only jobs that declare it can sign in.
5. Store `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID` as GitHub secrets. No client secret exists.
6. The workflow `jobs-workload-identity.yml` sets `permissions: id-token: write` and `DATABRICKS_AUTH_TYPE: github-oidc`. Why: GitHub only issues the token when the job asks for it.

Policy command:
```bash
databricks account service-principal-federation-policy create <sp-numeric-id> --json '{
  "oidc_policy": {
    "issuer": "https://token.actions.githubusercontent.com",
    "audiences": ["<audience>"],
    "subject": "repo:<org>@<org-id>/<repo>@<repo-id>:environment:dev"
  }
}'
```

### Without a matching policy (tested)
The workflow fails at the first Databricks call, `bundle validate`, with the message below. It lists the issuer, subject and audience the policy must have, so you can copy them into the policy:
```
Error: failed during request visitor: github-oidc auth: Post "<workspace-url>/oidc/v1/token": {"error":"invalid_grant", ..., "error_description":"Failed to process token: TOKEN_INVALID (Ensure a valid federation policy has been configured). Valid federation policy for provided token: {issuer: 'https://token.actions.githubusercontent.com', subject: 'repo:<org>@<org-id>/<repo>@<repo-id>:environment:dev', audience: '<workspace-url>/oidc/v1/token'}"}
```
The subject shows the numeric form for a repository created after July 15, 2026. If you cannot create the policy, because you have no access to the account console, use the OAuth M2M secret above.

## Personal access token (legacy)
Databricks recommends OAuth instead ([PAT page](https://docs.databricks.com/dev-tools/auth/pat), labelled "legacy"). Set `DATABRICKS_HOST` and `DATABRICKS_TOKEN`, rotate or delete the token when you finish.

## Trap: an exported token overrides OAuth
- Symptom: `databricks auth describe` says `Authenticated with: pat` after a U2M login.
- Why: `DATABRICKS_HOST` and `DATABRICKS_TOKEN` in the environment take priority over a profile (observed on CLI 1.31.0).
- Check: `env | grep -E '^DATABRICKS_'` and `databricks auth describe`. For U2M it must say `databricks-cli`.
- Fix: `unset DATABRICKS_TOKEN DATABRICKS_HOST` and set `DATABRICKS_CONFIG_PROFILE=<profile>`.

## Trap: BUNDLE_VAR_* overrides bundle defaults
`BUNDLE_VAR_<name>` in your shell replaces a variable's default silently. Check with `env | grep '^BUNDLE_VAR_'` and unset what you did not mean to set. Details in [variables and targets](../core/variables-and-targets.md).

## Cloud-specific auth types
This guide uses types that are not tied to one cloud. The Databricks docs list further types per cloud, which this guide does not cover:
- Azure only: Azure managed service identity, Microsoft Entra ID service principal, Azure CLI and Microsoft Entra ID user authorization ([Azure Databricks authentication](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/auth/)).
- Google Cloud only: Google Cloud Platform credentials and Google Cloud Platform ID authorization ([Databricks on Google Cloud authentication](https://docs.databricks.com/gcp/en/dev-tools/auth/)).
