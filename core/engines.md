# Deployment engines

Tested with Databricks CLI 1.31.0.



- The direct engine is the only engine. The Terraform engine was removed in Databricks CLI v1.20.0. `bundle.engine: terraform` and `DATABRICKS_BUNDLE_ENGINE=terraform` now return an error ([v1.20.0 release notes](https://github.com/databricks/cli/releases/tag/v1.20.0)).
- The direct engine became generally available and the default for new deployments in v1.3.0 ([v1.3.0 release notes](https://github.com/databricks/cli/releases/tag/v1.3.0)).
- Bundles that hold Terraform state are migrated on deploy. A failed migration stops the deploy instead of falling back.
- Pinning the CLI to v1.19 is a temporary bridge for migrating older bundles, not a way to keep Terraform.
- Some resources work only with the direct engine, among them catalogs, external locations, Unity Catalog secrets, cluster policies and instance pools ([engine guide](https://docs.databricks.com/dev-tools/bundles/direct)).
- Behavior difference: removing a setting from `databricks.yml` resets it to the resource default on the next deploy with the direct engine ([engine guide](https://docs.databricks.com/dev-tools/bundles/direct)).
- Tested: all deploys in this repository ran on the direct engine. Note that this environment had `DATABRICKS_BUNDLE_ENGINE=direct` set in the shell.
- Tested: on CLI 1.31.0, `bundle destroy` attempts to read `terraform.tfstate` (after `resources.json`) even though the Terraform engine is gone. We saw this when the token could not read the workspace: `Error: reading terraform.tfstate: opening: Provided OAuth token does not have required scopes: <scopes>`. The run shows the read is attempted, not that the file is used.
