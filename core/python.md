# Define resources in Python

Tested with Databricks CLI 1.31.0.

Resources can be written as Python code instead of YAML. This helps when you generate many similar jobs, share logic between them, or want editor completion and type checks. The bundle in [experiments/python-bundle](../experiments/python-bundle/databricks.yml) defines the [jobs example](../jobs/README.md) in Python. Docs: [Python support in bundles](https://docs.databricks.com/dev-tools/bundles/python).

## Set up
1. Use Python 3.10 or later. The `databricks-bundles` package requires it (tested with 3.13).
2. Create a virtual environment in the bundle folder and install the package:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install databricks-bundles
   ```
3. Tell the bundle where the venv is and which function loads resources:
   ```yaml
   python:
     venv_path: .venv
     resources:
       - "resources:load_resources"
   ```
4. Keep `databricks.yml` for the bundle name, variables and targets. Python adds resources; it does not replace the file.

## The loader
`resources/__init__.py` returns every resource defined in the package:
```python
from databricks.bundles.core import Bundle, Resources, load_resources_from_current_package_module


def load_resources(bundle: Bundle) -> Resources:
    """Load every Job, Pipeline and other resource defined in this package."""
    return load_resources_from_current_package_module()
```
Any module-level `Job` (or other resource) in the `resources` package is added, under its variable name.

## The job in Python (tested)
```python
from databricks.bundles.jobs import (
    Environment,
    Job,
    JobEnvironment,
    JobParameterDefinition,
    NotebookTask,
    SparkPythonTask,
    Task,
    TaskDependency,
)

daily_sales = Job(
    name="dab-python-jobs-daily-sales-${var.suffix}",
    description="Writes an orders table, then reads it back and checks the row count.",
    max_concurrent_runs=1,
    parameters=[
        JobParameterDefinition(name="catalog", default="${var.catalog}"),
        JobParameterDefinition(name="schema", default="${var.schema}"),
    ],
    environments=[
        JobEnvironment(environment_key="serverless", spec=Environment(environment_version="4")),
    ],
    tasks=[
        Task(
            task_key="write_orders",
            environment_key="serverless",
            spark_python_task=SparkPythonTask(
                python_file="src/write_orders.py",
                parameters=["{{job.parameters.catalog}}", "{{job.parameters.schema}}"],
            ),
        ),
        Task(
            task_key="read_orders",
            depends_on=[TaskDependency(task_key="write_orders")],
            environment_key="serverless",
            notebook_task=NotebookTask(
                notebook_path="src/read_orders.py",
                base_parameters={"catalog": "{{job.parameters.catalog}}", "schema": "{{job.parameters.schema}}"},
            ),
        ),
    ],
)
```
- Variable references such as `${var.catalog}` stay plain strings; the CLI resolves them, so the same variables and targets work as in YAML.
- Paths such as `src/write_orders.py` are relative to the folder that holds `databricks.yml`, not to the Python file. A path written like the YAML version (`../src/...`) fails with `path ... is not contained in sync root path`.

## Deploy and run (tested)
```bash
export BUNDLE_VAR_suffix=<suffix>
databricks bundle validate --var catalog=<catalog> --var schema=<schema>
databricks bundle deploy --var catalog=<catalog> --var schema=<schema>
databricks bundle run daily_sales --var catalog=<catalog> --var schema=<schema>
databricks bundle destroy --var catalog=<catalog> --var schema=<schema> --auto-approve
```
The run ended `TERMINATED SUCCESS`, the `write_orders` task printed `wrote <catalog>.<schema>.orders`, and `bundle summary` listed the job `daily_sales`. Destroy removed the job. The `orders` table stays; drop it with `DROP TABLE <catalog>.<schema>.orders`.

## References
- [Python support in bundles](https://docs.databricks.com/dev-tools/bundles/python)
- [Bundle variables](https://docs.databricks.com/dev-tools/bundles/variables)
