CREATE MATERIALIZED VIEW dab_pipelines_numbers
AS SELECT id, id * id AS square FROM range(5);
