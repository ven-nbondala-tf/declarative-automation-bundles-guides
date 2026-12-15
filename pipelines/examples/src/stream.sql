CREATE STREAMING TABLE landed_orders
AS SELECT * FROM STREAM read_files('${landing_path}', format => 'csv', header => true);
