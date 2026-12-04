-- Q4: Revenue concentration by product category.
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
    COUNT(*)                      AS items_sold,
    ROUND(SUM(i.price), 2)        AS revenue,
    ROUND(SUM(i.freight_value), 2) AS freight,
    ROUND(100.0 * SUM(i.freight_value) / NULLIF(SUM(i.price), 0), 1) AS freight_pct_of_price
FROM order_items i
JOIN orders o      ON o.order_id = i.order_id AND o.order_status = 'delivered'
JOIN products p    ON p.product_id = i.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
GROUP BY 1
ORDER BY revenue DESC
LIMIT 15;
