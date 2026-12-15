# Declarative Automation Bundles guides

Declarative Automation Bundles (formerly Databricks Asset Bundles, or DABs) let you define Databricks jobs, pipelines, dashboards, apps and other objects as YAML files, keep them in Git, and deploy them the same way to every workspace.

This repository is a practical guide to bundles. Each object type has its own small project that you can deploy as it is, and a README that explains every step and why it is needed. Every example was deployed and destroyed, and run where the object runs, on a real Databricks workspace. Anything marked tested ran on Databricks CLI 1.31.0. Everything else links to the Databricks documentation it comes from.

This guide covers jobs, pipelines, dashboards and apps. Unity Catalog objects such as catalogs and schemas are often managed separately, for example with Terraform, and aren't covered here.

## The map

```mermaid
mindmap
  root((Declarative Automation Bundles))
    databricks.yml
      bundle
      include
      variables
      workspace
      sync
      artifacts
      permissions
      run_as
      presets
      resources
      targets
    Targets and modes
      development
      production
      default target
    Resources
      Data engineering
        jobs
        pipelines
        job_run
      Analytics and apps
        dashboards
        apps
    Commands
      init
      validate
      plan
      deploy
      run
      summary
      destroy
      generate
      deployment bind
    Authentication
      OAuth U2M
      OAuth M2M
      Workload identity federation
      PAT
    Permissions
      top-level permissions
      resource permissions
      Unity Catalog grants
      run_as and ownership
    CI/CD
      OAuth M2M workflow
      Federation workflow
    Deployment engine
```

Open the [interactive map](https://ven-nbondala-tf.github.io/declarative-automation-bundles-guides/) to click through each part and jump to its guide.

## Your first bundle in 5 minutes

This is the shortest path from nothing to a running job. It uses the default Python template that ships with the CLI and ran on CLI 1.31.0.

1. Sign in once ([auth](auth/README.md)):
   ```bash
   databricks auth login --host <workspace-url>
   ```
2. Create the project from the template. Run it without a config file to answer the prompts, or use a file to skip them:
   ```bash
   echo '{"project_name":"first_bundle","include_job":"yes","include_pipeline":"no","include_python":"no","serverless":"yes","language":"python"}' > init.json
   databricks bundle init default-python --config-file init.json
   cd first_bundle
   ```
   The template writes your workspace URL and your user name into `databricks.yml`. Keep that file out of a public repository.
3. The sample job reads from a schema named by the `schema` variable, which defaults to your short user name in the `dev` target. That schema must exist, so pass one that does:
   ```bash
   databricks bundle deploy --var schema=<existing schema>
   ```
4. Run it:
   ```bash
   databricks bundle run sample_job --var schema=<existing schema>
   ```
   The run ended `TERMINATED SUCCESS`.
5. Remove everything the bundle created:
   ```bash
   databricks bundle destroy --var schema=<existing schema> --auto-approve
   ```

If you skip the `--var schema` option, the run fails with `[SCHEMA_NOT_FOUND] The schema <catalog>.<your user name> cannot be found`. Create that schema, or deploy with `--var schema=<existing schema>`. From here, open the [jobs guide](jobs/README.md) to see how a bundle is built up, or [troubleshooting](core/troubleshooting.md) when something fails.

## How to use this repository

1. Set up authentication once, using [auth/](auth/README.md).
2. Open the folder for the object you want to deploy, for example [jobs/](jobs/README.md).
3. Deploy it from your machine by following its README.
4. Deploy the same project from GitHub Actions with the matching workflow in `.github/workflows/`.
5. Use [core/](core/configuration.md) when you need the details that apply to every bundle: variables, targets, permissions and commands.

Each project folder stands on its own. You can copy one folder and its workflow into your own repository, and they work without the rest.

## Project structure

```
.
├── auth/                  How to sign in: on your machine, and from GitHub Actions
├── core/                  What applies to every bundle
│   ├── configuration.md       Every top-level key in databricks.yml
│   ├── variables-and-targets.md   Variables, targets, development and production mode
│   ├── permissions.md         Permissions, Unity Catalog grants, run_as and ownership
│   ├── commands.md            What each bundle command creates or changes in the workspace
│   ├── engines.md             The deployment engine and moving older bundles to it
│   ├── environments.md        dev, staging and prod in one bundle, and the promotion flow
│   ├── existing-resources.md  Generate, bind and unbind existing jobs
│   ├── python.md              Define resources in Python instead of YAML
│   └── troubleshooting.md     Every error we hit, grouped by message
├── jobs/                  Lakeflow Jobs
├── pipelines/             Lakeflow pipelines
├── dashboards/            AI/BI dashboards
├── apps/                  Databricks Apps
├── experiments/           Tests behind specific findings, such as which secret scopes a deploy needs
├── scripts/               The generator for the field reference tables
└── .github/workflows/     One workflow per object and sign-in type
```

## What each object folder contains

Every object has the same sections, so once you have read one, you know your way around the others.

- `databricks.yml`: a working bundle for that object.
- `src/`: the code or file the object runs or shows.
- `README.md`: the guide for that object, in this order:
  1. What it deploys
  2. Prerequisites
  3. Folder layout
  4. databricks.yml explained line by line, with why each line is there
  5. The options you need most often, each with YAML, why you would use it and a link to the documentation
  6. Permissions for this object
  7. Deploy from your machine
  8. Deploy from GitHub with OAuth machine-to-machine
  9. Deploy from GitHub with workload identity federation
  10. Check it worked
  11. Update and destroy
  12. Errors we hit, with the exact message
  13. References
- `REFERENCE.md`: every field the object supports, generated from `databricks bundle schema`. Each field shows its type, whether it is required, its description, and whether we tested it.

## Signing in

| Where you deploy from | Sign-in type | Covered in |
|---|---|---|
| Your own machine | OAuth user-to-machine (`databricks auth login`) | [auth/](auth/README.md) |
| GitHub Actions, with a stored secret | OAuth machine-to-machine with a scoped service principal secret | [auth/](auth/README.md) |
| GitHub Actions, with no stored secret | Workload identity federation | [auth/](auth/README.md) |
| Older setups | Personal access token, documented only, not recommended | [auth/](auth/README.md) |

## Things the docs don't tell you

While building this guide we found behaviour that the documentation does not describe, or describes differently. Each finding is written up where it applies, with the CLI version and the exact output. A few examples:

- `bundle validate` creates an empty folder in your workspace. ([written up in commands](core/commands.md#validate-creates-a-folder))
- With `cascade_on_destroy` omitted, `bundle destroy` prints that it will delete a pipeline's tables, but the tables are retained (retaining is documented; the message is not). ([written up in pipelines](pipelines/README.md#12-errors-we-hit))
- An exported `DATABRICKS_TOKEN` quietly overrides your OAuth login. ([written up in variables and targets](core/variables-and-targets.md#an-exported-token-overrides-your-oauth-login))
- `BUNDLE_VAR_*` variables left in your shell replace the defaults in `databricks.yml` without a warning. ([written up in variables and targets](core/variables-and-targets.md#bundle_var_-overrides-the-defaults-in-databricksyml))
- `workspace` is the first scope a deploy needs: `bundle validate` fails with `Provided OAuth token does not have required scopes: workspace` when it is missing. ([written up in the scope test](experiments/scope-test/README.md#answer))
- `run_as` changes who runs the job, not who owns it: the deploying user stays creator and owner. ([written up in permissions](core/permissions.md#4-run_as-and-ownership))
- `bundle generate` without `bundle deployment bind` creates a second copy on the next deploy. ([written up in existing resources](core/existing-resources.md#2-deploying-without-bind-creates-a-copy-tested))
- Every declared variable needs a value in every target, even a target that does not use it. ([written up in variables and targets](core/variables-and-targets.md#every-declared-variable-needs-a-value-in-every-target-tested))
- The workload identity token's audience was `<workspace-url>/oidc/v1/token`, not the account ID the docs recommend. ([written up in auth](auth/README.md#without-a-matching-policy-tested))

## Keeping it current

Bundles change with each CLI release. The field tables are generated by `scripts/gen-reference`, so they can be rebuilt for a newer CLI. Each page states the CLI version it was tested with. When an object folder ships, add its node to the map in the README and in `docs/index.html`.

## License

Apache 2.0. See `LICENSE`.

Not affiliated with or endorsed by Databricks.
