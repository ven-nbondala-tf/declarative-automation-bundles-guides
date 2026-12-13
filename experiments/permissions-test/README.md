# Permissions test

Tested with Databricks CLI 1.31.0.

Question: how do per-job and top-level permissions land on a job, and who owns it?

## Setup
- Two test service principals with no credentials, created and deleted by the test script in the same session. Nothing in this folder holds a secret.
- `databricks.yml` defines three jobs: one granting the second principal `CAN_VIEW`, one granting `CAN_MANAGE_RUN`, and one with no entry. A top-level `permissions` entry grants the second principal a level taken from the variable `top_level`.
- Set `BUNDLE_VAR_sp_b` to the application ID of the principal that receives the permissions.

## Results
See [core/permissions.md](../../core/permissions.md). In short: top-level `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE` landed on a job as `CAN_VIEW`, `CAN_MANAGE_RUN` and `CAN_MANAGE`; a per-job entry kept its own level; the deploying user was `IS_OWNER` in development and production mode.

A job with `run_as` set to a service principal failed to deploy with `Cannot bind the service principal provided in 'run_as' field ... must have 'servicePrincipal.user' role on the service principal. (403 PERMISSION_DENIED)`, and the permissions API for service principals returned `Endpoint not supported`.
