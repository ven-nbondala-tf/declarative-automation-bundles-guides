# Existing resources: generate, bind and unbind

Tested with Databricks CLI 1.31.0.

If a job already exists in the workspace, you can pull its definition into a bundle with `bundle generate` and hand its management to the bundle with `bundle deployment bind`. This page follows one job from creation with the CLI to unbind. Docs: [bundle commands](https://docs.databricks.com/dev-tools/cli/bundle-commands).

## 1. Generate the YAML (tested)
Why: write the job and its notebook into the bundle instead of copying them by hand.
```bash
databricks bundle generate job --existing-job-id <job-id> --key imported
```
The command wrote `resources/imported.job.yml` and downloaded the notebook to `src/hello.py`. The YAML contains every field the job returned, including defaults such as `timeout_seconds: 0`, `run_if: ALL_SUCCESS` and empty `email_notifications: {}`. The notebook path became relative: `../src/hello.py`.
```yaml
resources:
  jobs:
    imported:
      name: <job name>
      tasks:
        - task_key: hello
          notebook_task:
            notebook_path: ../src/hello.py
            source: WORKSPACE
```
(shortened; the generated file also lists the defaults.)

## 2. Deploying without bind creates a copy (tested)
`generate` does not link the bundle to the job. Deploying right away created a second job with the same name (two jobs afterwards), and destroying the bundle deleted only the copy; the original remained.

## 3. Bind (tested)
Why: tell the bundle that the YAML resource and the existing job are the same object.
```bash
databricks bundle deployment bind imported <job-id> --auto-approve
```
Output: `Successfully bound job with an id '<job-id>'`, then `Run 'bundle deploy' to deploy changes to your workspace`. After the name in the YAML was changed, `bundle plan` showed `update jobs.imported`, and `bundle deploy` reported `0 created, 1 changed`. The job kept its ID and took the new name, and there was still one job.

## 4. Unbind (tested)
Why: stop the bundle from managing the job without deleting it.
```bash
databricks bundle deployment unbind imported
```
After unbind, `bundle destroy` deleted nothing (`Destroy: 0 deleted`) and the job was still in the workspace. Delete it yourself if you no longer need it.

## References
- [Bundle commands](https://docs.databricks.com/dev-tools/cli/bundle-commands)
