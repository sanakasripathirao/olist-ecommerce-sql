-- Q10: Does a late delivery kill the customer relationship?
-- 97% of customers never place a second order, so a bad first experience is
-- expensive in a way a single-order view cannot show.
WITH delivered AS (
    SELECT
        o.order_id,
        o.customer_id,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
),
per_customer AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT d.order_id)                                  AS orders,
        MAX(CASE WHEN d.delay_days > 0 THEN 1 ELSE 0 END)           AS had_late_order
    FROM delivered d
    JOIN customers c ON c.customer_id = d.customer_id
    GROUP BY 1
)
SELECT
    CASE WHEN had_late_order = 1 THEN 'had a late order' ELSE 'no late order' END AS experience,
    COUNT(*)                                                      AS customers,
    ROUND(100.0 * SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_repeat_customers,
    ROUND(AVG(orders), 3)                                         AS avg_orders_per_customer
FROM per_customer
GROUP BY 1
ORDER BY 1;
