# Authentication

One setup per auth type. CLI version tested: v1.31.0.

| Type | Folder | Status |
|---|---|---|
| OAuth U2M (attended) | [u2m](u2m/README.md) | tested locally with the real U2M profile |
| OAuth M2M (unattended) | [oauth-m2m](oauth-m2m/README.md) | all-apis secret tested on GitHub Actions; jobs-only and jobs+sql secrets failed to authenticate |
| Workload identity federation | [workload-identity-federation](workload-identity-federation/README.md) | not yet tested |
| PAT | [pat](pat/README.md) | documentation only |

A shell that exports `DATABRICKS_TOKEN` and `DATABRICKS_HOST` silently replaces your profile, so a "U2M" test can run on a token. Check with `databricks auth describe`.
