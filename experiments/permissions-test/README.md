# Permissions test

Tested with Databricks CLI 1.31.0.

Question: how do per-job and top-level permissions land on a job, and who owns it?

## Setup
- Two test service principals with no credentials, created and deleted by the test script in the same session. Nothing in this folder holds a secret.
- `databricks.yml` defines three jobs: one granting the second principal `CAN_VIEW`, one granting `CAN_MANAGE_RUN`, and one with no entry. A top-level `permissions` entry grants the second principal a level taken from the variable `top_level`.
- Two apps (`use_app`, `plain_app`) check the app levels. Each app has its own source folder, because apps in one bundle cannot share one.
- Five dashboards (`read_ds`, `run_ds`, `edit_ds`, `manage_ds`, `plain_ds`) check the dashboard levels. They need no extra setup, and `warehouse_id` is looked up by name.
- Set `BUNDLE_VAR_sp_b` to the application ID of the principal that receives the permissions.

## Results
See [core/permissions.md](../../core/permissions.md). In short: top-level `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE` landed on a job as `CAN_VIEW`, `CAN_MANAGE_RUN` and `CAN_MANAGE`; a per-job entry kept its own level; the deploying user was `IS_OWNER` in development and production mode.

A job with `run_as` set to a service principal failed to deploy with `403 PERMISSION_DENIED` until the deploying user was granted the Service Principal User role. With the grant, creator and owner stayed the deploying user and `run_as` was the service principal, in development and production mode. The grant and the principal were removed afterwards. Set `BUNDLE_VAR_sp_a` for the `run_as` principal.

Dashboard results are in [core/permissions.md](../../core/permissions.md#dashboards-tested). To test only dashboards, deploy without the `run_as` job and pipeline, which need the Service Principal User role on `sp_a`.

App results are in [core/permissions.md](../../core/permissions.md#apps-tested).
