CREATE MATERIALIZED VIEW clean_orders (
  CONSTRAINT positive_amount EXPECT (amount > 0) ON VIOLATION DROP ROW,
  CONSTRAINT has_id EXPECT (id IS NOT NULL)
)
AS SELECT * FROM VALUES (1, 10.0), (2, -5.0), (3, 7.5), (CAST(NULL AS INT), 3.0) AS t(id, amount);
