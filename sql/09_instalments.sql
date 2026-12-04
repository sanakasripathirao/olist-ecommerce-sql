-- Q9: Do customers who pay in instalments spend more?
WITH order_value AS (
    SELECT
        order_id,
        SUM(payment_value)          AS order_total,
        MAX(payment_installments)   AS max_installments
    FROM payments
    GROUP BY 1
)
SELECT
    CASE
        WHEN max_installments = 1 THEN '1. paid in full'
        WHEN max_installments <= 3 THEN '2. 2-3 instalments'
        WHEN max_installments <= 6 THEN '3. 4-6 instalments'
        ELSE                           '4. 7+ instalments'
    END AS payment_bucket,
    COUNT(*)                        AS orders,
    ROUND(AVG(order_total), 2)      AS avg_order_value,
    ROUND(SUM(order_total), 2)      AS total_value
FROM order_value
WHERE max_installments IS NOT NULL
GROUP BY 1
ORDER BY 1;
