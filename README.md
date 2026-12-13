# Declarative Automation Bundles guides

Runnable bundles for the Declarative Automation Bundles series (formerly Databricks Asset Bundles). Each folder is a standalone bundle with its own README.

CLI version tested: Databricks CLI v1.31.0. Workspace: Databricks on AWS.

| Folder | Topic | Status |
|---|---|---|
| hub/ | Layout, targets, deployment modes | tested locally |
| jobs/ | Jobs | tested locally |
| pipelines/ | Pipelines | tested locally |
| dashboards/ | Dashboards | tested locally |
| apps/ | Apps | tested locally |
| core/ | Configuration, permissions, variables and targets, commands, engines | permissions not tested |
| auth/u2m/ | OAuth user-to-machine | tested locally |
| auth/oauth-m2m/ | OAuth machine-to-machine with a scoped secret | tested (see auth/README.md) |
| auth/workload-identity-federation/ | GitHub Actions without stored secrets | not yet tested |
| auth/pat/ | Personal access token (legacy) | documentation only |

Workflows live in `.github/workflows/`, one file per CI folder, scoped to that folder with `paths:`.
Replace every `<placeholder>`. Never commit `.env`.

The field tables in each README are generated: `scripts/gen-reference` reads `databricks bundle schema` and rewrites only the text between the generated markers.
