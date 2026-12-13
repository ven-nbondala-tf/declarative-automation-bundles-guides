# Declarative Automation Bundles guides

Runnable bundles for the Declarative Automation Bundles series (formerly Databricks Asset Bundles). Each folder is a standalone bundle with its own README.

CLI version tested: Databricks CLI v1.31.0. Workspace: Databricks on AWS.

| Folder | Topic | Status |
|---|---|---|
| hub/ | Layout, targets, deployment modes | scaffolded |
| auth/u2m/ | OAuth user-to-machine | tested locally |
| auth/oauth-m2m/ | OAuth machine-to-machine with a scoped secret | not yet tested |
| auth/workload-identity-federation/ | GitHub Actions without stored secrets | not yet tested |
| auth/pat/ | Personal access token (legacy) | documentation only |

Workflows live in `.github/workflows/`, one file per CI folder, scoped to that folder with `paths:`.
Replace every `<placeholder>`. Never commit `.env`.
