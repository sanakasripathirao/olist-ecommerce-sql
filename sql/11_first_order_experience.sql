-- Q11: Corrected version of Q10.
-- Q10 is confounded: a customer who orders five times has five chances to hit a
-- late delivery, so "had a late order" correlates with being a repeat customer
-- by construction. This restricts the test to each customer's FIRST delivered
-- order and asks whether a late first order predicts a second order at all.
WITH delivered AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_purchase_timestamp AS purchased_at,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
),
ranked AS (
    SELECT
        c.customer_unique_id,
        d.order_id,
        d.purchased_at,
        d.delay_days,
        ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id ORDER BY d.purchased_at) AS rn,
        COUNT(*)   OVER (PARTITION BY c.customer_unique_id)                           AS total_orders
    FROM delivered d
    JOIN customers c ON c.customer_id = d.customer_id
)
SELECT
    CASE WHEN delay_days > 0 THEN 'first order late' ELSE 'first order on time' END AS first_experience,
    COUNT(*)                                                       AS customers,
    ROUND(100.0 * SUM(CASE WHEN total_orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_placed_second_order
FROM ranked
WHERE rn = 1
GROUP BY 1
ORDER BY 1;
