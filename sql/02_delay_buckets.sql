-- Q2: How steep is the drop-off? Review score by delivery delay bucket.
WITH delivered AS (
    SELECT
        o.order_id,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
),
bucketed AS (
    SELECT
        order_id,
        delay_days,
        CASE
            WHEN delay_days <= -30 THEN '1. early 30+ days'
            WHEN delay_days <= -1  THEN '2. early 1-29 days'
            WHEN delay_days <= 0   THEN '3. on time'
            WHEN delay_days <= 7   THEN '4. late 1-7 days'
            WHEN delay_days <= 30  THEN '5. late 8-30 days'
            ELSE                        '6. late 30+ days'
        END AS delay_bucket
    FROM delivered
),
dedup_reviews AS (
    SELECT order_id, MAX(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
)
SELECT
    b.delay_bucket,
    COUNT(*)                      AS orders,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN r.review_score = 5 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_5_star
FROM bucketed b
JOIN dedup_reviews r ON r.order_id = b.order_id
GROUP BY 1
ORDER BY 1;
