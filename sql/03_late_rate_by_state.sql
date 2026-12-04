-- Q3: Which states get the worst delivery experience?
WITH delivered AS (
    SELECT
        o.order_id,
        o.customer_id,
        julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) AS delivery_days,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
)
SELECT
    c.customer_state,
    COUNT(*)                                                          AS orders,
    ROUND(AVG(d.delivery_days), 1)                                    AS avg_delivery_days,
    ROUND(100.0 * SUM(CASE WHEN d.delay_days > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_late
FROM delivered d
JOIN customers c ON c.customer_id = d.customer_id
GROUP BY 1
HAVING COUNT(*) >= 200
ORDER BY pct_late DESC;
