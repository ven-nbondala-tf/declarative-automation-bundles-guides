# Permissions

Tested with Databricks CLI 1.31.0.

Source: [bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions) (last updated Nov 17, 2026 on the page). The tests are in [experiments/permissions-test](../experiments/permissions-test/README.md).

## What was tested and what was not
- Tested, with two test service principals that have no credentials and were deleted afterwards: per-job permissions, top-level permissions, precedence between them, and who is creator, run_as and owner of a job in development and production mode.
- Not tested: a job that runs as a service principal. The deploy failed, see section 4.
- Not tested: groups. Creating account groups needs an account-level login, which was not available.
- Not tested: Unity Catalog grants.

## 1. Top-level permissions
A top-level `permissions` mapping applies to the jobs in the bundle. Allowed levels are `CAN_VIEW`, `CAN_MANAGE` and `CAN_RUN` ([page](https://docs.databricks.com/dev-tools/bundles/permissions)). Each entry names a `user_name`, `group_name` or `service_principal_name`.

How the level lands on a job, from the permissions API after deploy (tested):

| Top-level level | Level on a job without its own entry |
|---|---|
| `CAN_VIEW` | `CAN_VIEW` |
| `CAN_RUN` | `CAN_MANAGE_RUN` |
| `CAN_MANAGE` | `CAN_MANAGE` |

Changing the level and deploying again updated the job in place ("1 changed").

## 2. Per-resource permissions
Levels per resource, from the page:
- Alerts: CAN_EDIT, CAN_MANAGE, CAN_READ, CAN_RUN
- Apps: CAN_MANAGE, CAN_USE
- Clusters: CAN_ATTACH_TO, CAN_MANAGE, CAN_RESTART
- Dashboards: CAN_EDIT, CAN_MANAGE, CAN_RUN, CAN_READ*
- Jobs: CAN_MANAGE, CAN_MANAGE_RUN, CAN_VIEW, IS_OWNER
- Pipelines: CAN_MANAGE, CAN_RUN, CAN_VIEW, IS_OWNER
- SQL warehouse: CAN_MANAGE, CAN_USE, CAN_VIEW, CAN_MONITOR, IS_OWNER

Tested for jobs: an entry with `CAN_VIEW` for one principal and another job with `CAN_MANAGE_RUN` for the same principal. The permissions API showed exactly that level on each job.

Precedence, from the page: a resource-level entry for a principal overrides the top-level entry for that principal on that resource. Tested: with top-level `CAN_RUN` and then `CAN_MANAGE`, the job that listed the principal with `CAN_VIEW` kept `CAN_VIEW`, and the job without an entry took the top-level level.

## 3. Unity Catalog grants
Grants on schemas, volumes and catalogs use a `grants` list with `principal` and `privileges`. Not tested here.

## 4. run_as and ownership
Tested in a workspace with one human user:
- Development mode and production mode, with `run_as.user_name` set to the deploying user in production as the page requires: the permissions API lists the deploying user as `IS_OWNER`, and the job's creator and `run_as` user are that same user. The workspace `admins` group appears with `CAN_MANAGE (inherited)`.
- Production mode printed `Warning: run_as identity "<service principal>" is not in bundle top-level permissions` when `run_as` named a principal that top-level permissions did not list.
- `run_as` set to a service principal on a job failed at deploy:
  ```
  Error: cannot create resources.jobs.run_as_job: Cannot bind the service principal provided in 'run_as' field (dab-perm-a-<suffix>) to the job. The user creating or updating the job must have 'servicePrincipal.user' role on the service principal. (403 PERMISSION_DENIED)
  ```
  Granting that role through the permissions API on the service principal returned `Error: Endpoint not supported` in this workspace, so the case was not tested further. Because the job never deployed, we do not know who would own it.

## Open
Groups, Unity Catalog grants and a service principal as `run_as` still need an environment where those can be set up.
