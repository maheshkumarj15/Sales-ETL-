WITH totals AS (
    SELECT o.region, p.product_name, SUM(o.amount) AS total
    FROM orders o
    JOIN products p ON p.product_id = o.product_id
    GROUP BY o.region, p.product_name
),
ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY region ORDER BY total DESC) AS position
    FROM totals
)
SELECT region, position, product_name, total
FROM ranked
WHERE position <= 3
ORDER BY region, position;
