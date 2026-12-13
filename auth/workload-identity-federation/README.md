# Authentication: workload identity federation (GitHub Actions)

Use this when the workflow should hold no Databricks secret. GitHub issues a short-lived token and Databricks exchanges it for an OAuth token ([GitHub Actions federation](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)). Status: not yet tested in this repo.

Status labels: the [GitHub Actions page](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github) says "This feature is in Public Preview." The [general authentication page](https://docs.databricks.com/aws/en/dev-tools/auth/) lists OAuth token federation as "Recommended" and shows no status label.

CLI version tested: v1.31.0.

## Steps
1. Create a service principal and note its numeric ID and client ID. Why: the federation policy attaches to it.
2. Create a federation policy with issuer `https://token.actions.githubusercontent.com`, your Databricks account ID as the audience (the policy page says the account ID is used when you leave audiences out) and the exact subject, for example `repo:<github-org>/<github-repo>:environment:dev`. Why: Databricks only accepts tokens whose subject matches exactly. Repositories created, renamed or transferred on or after July 15, 2026 use a subject with numeric IDs.
3. Create a GitHub environment named `dev`. Why: the subject names the environment, so only jobs that declare it can sign in.
4. Set the variables `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID`. No secret is stored.
5. The workflow `.github/workflows/auth-workload-identity-federation.yml` sets `permissions: id-token: write` (so GitHub can issue the token) and `DATABRICKS_AUTH_TYPE: github-oidc`, then runs validate, deploy, run and destroy.
