-- Q1: Does a late delivery change the review score?
-- Headline question. Deduplicates reviews (547 orders have more than one).
WITH delivered AS (
    SELECT
        o.order_id,
        julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) AS delivery_days,
        julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS delay_days
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
),
dedup_reviews AS (
    SELECT order_id, MAX(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
)
SELECT
    CASE WHEN d.delay_days <= 0 THEN 'on time or early' ELSE 'late' END AS delivery_status,
    COUNT(*)                                                             AS orders,
    ROUND(AVG(r.review_score), 2)                                        AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_1_or_2_star
FROM delivered d
JOIN dedup_reviews r ON r.order_id = d.order_id
GROUP BY 1
ORDER BY avg_review_score DESC;
