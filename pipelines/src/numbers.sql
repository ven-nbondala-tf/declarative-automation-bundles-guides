CREATE MATERIALIZED VIEW dab_pipelines_numbers
AS SELECT id, id * id AS squared FROM range(5);
