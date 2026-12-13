# Authentication

One setup per auth type. CLI version tested: v1.31.0.

| Type | Folder | Status |
|---|---|---|
| OAuth U2M (attended) | [u2m](u2m/README.md) | tested locally with the real U2M profile |
| OAuth M2M (unattended) | [oauth-m2m](oauth-m2m/README.md) | all-apis secret tested on GitHub Actions; jobs-only and jobs+sql secrets failed to authenticate |
| Workload identity federation | [workload-identity-federation](workload-identity-federation/README.md) | not yet tested |
| PAT | [pat](pat/README.md) | documentation only |

## Trap: an exported token overrides OAuth
- Symptom: `databricks auth describe` says `Authenticated with: pat` after a U2M login.
- Why: `DATABRICKS_HOST` and `DATABRICKS_TOKEN` in the environment take priority over a profile (observed on CLI v1.31.0).
- Check: `env | grep -E '^DATABRICKS_'` and `databricks auth describe`. For U2M it must say `databricks-cli`.
- Fix: `unset DATABRICKS_TOKEN DATABRICKS_HOST` and set `DATABRICKS_CONFIG_PROFILE=<profile>`.

## Trap: BUNDLE_VAR_* overrides bundle defaults
`BUNDLE_VAR_<name>` in your shell replaces a variable's default silently. Check with `env | grep '^BUNDLE_VAR_'` and unset what you did not mean to set. Details in [variables and targets](../core/variables-and-targets.md).
