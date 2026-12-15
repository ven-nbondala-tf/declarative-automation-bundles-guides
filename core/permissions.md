# Permissions

Tested with Databricks CLI 1.31.0.

Source: [bundle permissions](https://docs.databricks.com/dev-tools/bundles/permissions) (last updated Nov 17, 2026 on the page). The tests are in [experiments/permissions-test](../experiments/permissions-test/README.md).

## Who owns a job
`run_as` changes who the job runs as, not who owns it: the user who deploys the bundle stays creator and `IS_OWNER`. Tested with a test service principal in development and production mode (details in section 4).

| Target | Creator | run_as | Owner (`IS_OWNER`) |
|---|---|---|---|
| development, job with `run_as` service principal | deploying user | service principal | deploying user |
| development, job without `run_as` | deploying user | deploying user | deploying user |
| production, `run_as` service principal at target level | deploying user | service principal | deploying user |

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

### Pipelines (tested)
The same checks on pipelines, with two test service principals that have no credentials:
- Per-pipeline `CAN_VIEW` and `CAN_RUN` for another principal appeared on the permissions API as set.
- Top-level `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE` landed on a pipeline without its own entry as `CAN_VIEW`, `CAN_RUN` and `CAN_MANAGE`. Unlike jobs, `CAN_RUN` stays `CAN_RUN`.
- A pipeline that lists the principal itself kept its own level while the top-level level changed.
- `run_as.service_principal_name` on a pipeline showed that principal as `run_as`; the deploying user stayed creator and `IS_OWNER`.

### Dashboards (tested)
The same checks on dashboards, with two test service principals that have no credentials:
- Per-dashboard `CAN_READ`, `CAN_RUN`, `CAN_EDIT` and `CAN_MANAGE` appeared on the permissions API as set.
- Top-level `CAN_VIEW` landed on a dashboard without its own entry as a direct `CAN_READ` plus an inherited `CAN_READ`. Top-level `CAN_RUN` appeared only as an inherited `CAN_RUN`. Top-level `CAN_MANAGE` appeared as a direct `CAN_MANAGE` plus an inherited `CAN_MANAGE`.
- A dashboard with its own `CAN_READ` entry kept it, and the higher top-level level appeared next to it as an inherited entry.
- The deploying user showed `CAN_MANAGE`, and `admins` an inherited `CAN_MANAGE`.

### Apps (tested)
The same checks on apps, with two test service principals that have no credentials:
- Per-app `CAN_USE` for another principal appeared on the permissions API as set.
- A top-level `CAN_USE` is rejected: `Error: invalid permission level: CAN_USE, allowed values: [CAN_MANAGE, CAN_VIEW, CAN_RUN]`.
- Top-level `CAN_VIEW` landed on an app without its own entry as `CAN_USE`, and top-level `CAN_MANAGE` as `CAN_MANAGE`. Top-level `CAN_RUN` created no entry on the app.
- An app that lists the principal itself kept its own `CAN_USE` while the top-level level changed.
- The deploying user showed `CAN_MANAGE`, and `admins` an inherited `CAN_MANAGE`.

## 3. Unity Catalog grants
Grants on schemas, volumes and catalogs use a `grants` list with `principal` and `privileges` ([resources reference](https://docs.databricks.com/dev-tools/bundles/resources)).

## 4. run_as and ownership
Tested in a workspace with one human user:
- Development mode and production mode, with `run_as.user_name` set to the deploying user in production as the page requires: the permissions API lists the deploying user as `IS_OWNER`, and the job's creator and `run_as` user are that same user. The workspace `admins` group appears with `CAN_MANAGE (inherited)`.
- Production mode printed `Warning: run_as identity "<service principal>" is not in bundle top-level permissions` when `run_as` named a principal that top-level permissions did not list.

### run_as a service principal: the 403 and the fix
Without the role, deploy fails:
```
Error: cannot create resources.jobs.run_as_job: Cannot bind the service principal provided in 'run_as' field (dab-perm-a-<suffix>) to the job. The user creating or updating the job must have 'servicePrincipal.user' role on the service principal. (403 PERMISSION_DENIED)
```
Fix: grant your user the **Service Principal User** role on that service principal. The role is account level. Creating a service principal gives you only the Manager role, and the docs state that managers do not inherit the User role ([Roles for managing service principals](https://docs.databricks.com/security/auth/access-control/service-principal-acl)).
- UI, account admin: account console, User management, Service principals tab, open the principal, Permissions tab, Grant access, choose your user and "Service principal: User", Save.
- UI, workspace admin who is Manager of the principal: Settings, Identity and access, Service principals Manage, open the principal, Permissions tab, Grant access.
- CLI or API, from the workspace (tested, no account login needed): read the rule set, then write it back with the etag. The PUT replaces all rules, so keep the Manager rule:
  ```bash
  databricks api get /api/2.0/preview/accounts/access-control/rule-sets --json '{"name": "accounts/<account-id>/servicePrincipals/<application-id>/ruleSets/default", "etag": ""}'
  databricks api put /api/2.0/preview/accounts/access-control/rule-sets --json '{
    "name": "accounts/<account-id>/servicePrincipals/<application-id>/ruleSets/default",
    "rule_set": {
      "name": "accounts/<account-id>/servicePrincipals/<application-id>/ruleSets/default",
      "grant_rules": [
        {"role": "roles/servicePrincipal.manager", "principals": ["users/<you>"]},
        {"role": "roles/servicePrincipal.user", "principals": ["users/<you>"]}
      ],
      "etag": "<etag>"
    }
  }'
  ```
  The docs show `databricks account access-control get-rule-set` and `update-rule-set` for the same calls on the account domain.
- Revoke: PUT again with only the Manager rule. Tested.

Result after the grant, with the permissions API and `jobs get` (a test service principal with no credentials, deleted afterwards):

The table is at the top of this page.

The principal's own entry on the job shows only the level the bundle granted it (`CAN_VIEW` here), not ownership.
