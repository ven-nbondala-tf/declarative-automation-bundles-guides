# Authentication: OAuth machine-to-machine (M2M)

Tested on Databricks on AWS, CLI 1.31.0.

Use this for unattended runs, such as CI. The docs list OAuth M2M as the first choice for unattended bundle authentication: [Authentication for bundles](https://docs.databricks.com/dev-tools/bundles/authentication). Status: not yet tested in this repo.



## Steps
1. Create a service principal for CI and give it only the access the bundle needs. Why: a machine identity keeps CI separate from a person.
2. Generate an OAuth secret for it and pick its scopes. Why: a scoped secret limits what a leaked secret can call ([scoped OAuth secrets](https://docs.databricks.com/dev-tools/auth/oauth-m2m)).
3. Store the secret as a GitHub secret named `DATABRICKS_CLIENT_SECRET`, and the host and client ID as variables `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID`. Why: the CLI reads these environment variables, so the workflow needs no login step.
4. For a local test, copy `.env.example` to `.env`, fill it in, and load it with `set -a; . ./.env; set +a`.
5. `databricks bundle validate`, `deploy`, `run hello`, then `destroy --auto-approve`. The workflow `.github/workflows/auth-oauth-m2m.yml` runs these four steps.
