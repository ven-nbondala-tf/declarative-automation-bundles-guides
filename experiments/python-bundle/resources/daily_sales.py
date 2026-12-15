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
