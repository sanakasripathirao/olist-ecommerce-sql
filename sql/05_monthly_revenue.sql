-- Q5: Monthly revenue with month-over-month growth (window function).
WITH monthly AS (
    SELECT
        substr(o.order_purchase_timestamp, 1, 7) AS month,
        ROUND(SUM(i.price), 2)                   AS revenue,
        COUNT(DISTINCT o.order_id)               AS orders
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    month,
    orders,
    revenue,
    ROUND(revenue - LAG(revenue) OVER (ORDER BY month), 2)                          AS mom_change,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 1)                       AS mom_pct
FROM monthly
ORDER BY month;
