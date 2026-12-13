# Authentication: OAuth user-to-machine (U2M)

Use this for attended work, where you sign in with a browser on your own machine. The docs recommend it for attended bundle work: [Authentication for bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/authentication).

CLI version tested: v1.31.0.

## Steps
1. Install the Databricks CLI ([install guide](https://docs.databricks.com/aws/en/dev-tools/cli/install)). Why: the CLI runs every bundle command.
2. `databricks auth login --host https://<workspace-host> --profile <profile>`. Why: it opens a browser, you approve the sign-in, and the CLI saves a profile in `~/.databrickscfg` and caches short-lived tokens, so you store no secret.
3. `databricks auth profiles`. Why: it shows whether the profile is valid before you deploy.
4. `cd auth/u2m`
5. `databricks bundle validate -p <profile>`. Why: it confirms the YAML and that your login can reach the workspace.
6. `BUNDLE_VAR_suffix=<suffix> databricks bundle deploy -p <profile>`. Why: the suffix keeps your test job separate from anyone else's.
7. `databricks bundle run hello -p <profile>`
8. `databricks bundle destroy -p <profile> --auto-approve`. Why: it removes the job and the uploaded files.

If `-p` is omitted, the `DEFAULT` profile is used.
