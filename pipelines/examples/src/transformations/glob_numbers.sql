CREATE MATERIALIZED VIEW glob_numbers
AS SELECT id, id * id AS square FROM range(5);
