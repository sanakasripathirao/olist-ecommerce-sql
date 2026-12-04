-- Q6: How much of the business is repeat purchase?
WITH per_customer AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    CASE
        WHEN n_orders = 1 THEN '1. one order'
        WHEN n_orders = 2 THEN '2. two orders'
        ELSE                   '3. three or more'
    END AS order_bucket,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM per_customer), 1) AS pct_of_customers
FROM per_customer
GROUP BY 1
ORDER BY 1;
