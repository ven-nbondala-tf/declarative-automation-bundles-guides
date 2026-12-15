CREATE MATERIALIZED VIEW strict_orders (
  CONSTRAINT positive_amount EXPECT (amount > 0) ON VIOLATION FAIL UPDATE
)
AS SELECT * FROM VALUES (1, 10.0), (2, -5.0) AS t(id, amount);
