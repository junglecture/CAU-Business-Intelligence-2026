-- Gross delivered baskets, UTC availability time. Final statuses are not filters.
WITH observed_orders AS (
 SELECT o.order_id, o.user_id, o.num_of_item,
        GREATEST(o.created_at, o.delivered_at, MAX(i.created_at), MAX(i.delivered_at)) AS observed_at
 FROM `bigquery-public-data.thelook_ecommerce.orders` AS o
 JOIN `bigquery-public-data.thelook_ecommerce.order_items` AS i
   ON o.order_id = i.order_id AND o.user_id = i.user_id
 WHERE o.delivered_at IS NOT NULL
 GROUP BY o.order_id, o.user_id, o.num_of_item, o.created_at, o.delivered_at
 HAVING COUNT(*) = o.num_of_item
    AND COUNTIF(i.delivered_at IS NULL OR i.sale_price <= 0
                OR i.sale_price IS NULL OR i.created_at IS NULL) = 0
)
SELECT i.id AS source_line_id, CAST(o.order_id AS STRING) AS order_id,
       CAST(o.user_id AS STRING) AS customer_id,
       CAST(i.product_id AS STRING) AS product_id,
       p.name AS product_name, p.category, u.country,
       o.observed_at AS order_datetime, 1.0 AS quantity,
       CAST(i.sale_price AS FLOAT64) AS unit_price,
       o.num_of_item AS expected_order_items
FROM observed_orders AS o
JOIN `bigquery-public-data.thelook_ecommerce.order_items` AS i ON o.order_id = i.order_id
JOIN `bigquery-public-data.thelook_ecommerce.users` AS u ON u.id = o.user_id
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p ON p.id = i.product_id
WHERE o.observed_at >= @start AND o.observed_at < @end
  AND u.country IS NOT NULL AND TRIM(u.country) != ''
ORDER BY o.order_id, i.id
