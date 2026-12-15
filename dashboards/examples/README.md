# Dashboards examples

Tested with Databricks CLI 1.31.0.

One bundle with a dashboard per option from the [dashboards guide](../README.md#5-options-you-need-most-often): a dashboard from a file, an inline dashboard, a dashboard with embedded credentials and a dashboard in its own folder.

## Setup
The dashboards read a small table. Create it once in a schema you own:
```sql
CREATE OR REPLACE TABLE <catalog>.<schema>.dab_dash_orders AS
SELECT * FROM VALUES (1, 'north', 10.0), (2, 'south', 20.0), (3, 'north', 5.5) AS t(id, region, amount);
```

## Deploy
```bash
cd dashboards/examples
export DATABRICKS_CONFIG_PROFILE=<profile>
export BUNDLE_VAR_suffix=<suffix>
databricks bundle deploy --var catalog=<catalog> --var schema=<schema>
databricks bundle summary --var catalog=<catalog> --var schema=<schema>
```
The deploy creates four dashboards and publishes each of them. Open the URLs from `bundle summary`.

## Production mode
The target `prod_personal` deploys the same dashboards in production mode, without the `[dev <name>]` prefix and with your user as `CAN_MANAGE`:
```bash
databricks bundle deploy -t prod_personal --var catalog=<catalog> --var schema=<schema>
```

## Clean up
```bash
databricks bundle destroy --auto-approve --var catalog=<catalog> --var schema=<schema>
databricks workspace delete --recursive /Workspace/Users/<you>/dab-dashboards-<suffix>
DROP TABLE <catalog>.<schema>.dab_dash_orders;
```
Destroy moves the dashboards to the workspace trash. The `parent_path` folder of `sales_in_folder` stays, so the second command removes it. Run the `DROP TABLE` in a SQL editor.
