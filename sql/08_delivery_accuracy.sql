-- Q8: How accurate is the delivery estimate, overall?
WITH delivered AS (
    SELECT
        julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) AS actual_days,
        julianday(o.order_estimated_delivery_date) - julianday(o.order_purchase_timestamp) AS estimated_days,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
)
SELECT
    COUNT(*)                          AS delivered_orders,
    ROUND(AVG(actual_days), 1)        AS avg_actual_days,
    ROUND(AVG(estimated_days), 1)     AS avg_estimated_days,
    ROUND(AVG(delay_days), 1)         AS avg_days_early,
    ROUND(100.0 * SUM(CASE WHEN delay_days > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_late
FROM delivered;
