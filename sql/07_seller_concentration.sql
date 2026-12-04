-- Q7: Seller concentration — how much revenue comes from the top decile of sellers?
WITH seller_revenue AS (
    SELECT
        i.seller_id,
        SUM(i.price) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id AND o.order_status = 'delivered'
    GROUP BY 1
),
ranked AS (
    SELECT
        seller_id,
        revenue,
        NTILE(10) OVER (ORDER BY revenue DESC) AS revenue_decile
    FROM seller_revenue
)
SELECT
    revenue_decile,
    COUNT(*)                 AS sellers,
    ROUND(SUM(revenue), 2)   AS revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM seller_revenue), 1) AS pct_of_revenue
FROM ranked
GROUP BY 1
ORDER BY 1;
