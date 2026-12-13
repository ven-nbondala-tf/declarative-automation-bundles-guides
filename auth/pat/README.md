# Authentication: personal access token (legacy)

Tested on Databricks on AWS, CLI 1.31.0.

Documentation only. Databricks recommends OAuth instead of personal access tokens ([PAT page](https://docs.databricks.com/dev-tools/auth/pat), labelled "legacy"). For unattended bundle runs the bundle docs list a token that belongs to a service principal second, after OAuth M2M ([Authentication for bundles](https://docs.databricks.com/dev-tools/bundles/authentication)). No token was created for this guide.

## Steps
1. Create the token as described in the [PAT page](https://docs.databricks.com/dev-tools/auth/pat). Why: the CLI needs a token value to send with each request.
2. Store it as a GitHub secret named `DATABRICKS_TOKEN` and set `DATABRICKS_HOST` as a variable. Why: the CLI reads both environment variables.
3. The workflow `.github/workflows/auth-pat.yml` runs validate, deploy, run and destroy.
4. Rotate or delete the token when you finish. Why: a token works until it expires or you revoke it.
