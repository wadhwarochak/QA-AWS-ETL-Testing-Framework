
-- Validate foreign-key relationships

SELECT 'orders.customer_id -> customers.customer_id' AS relationship,
       COUNT(*) AS orphan_records
FROM "rw-qa_etl_testing_db"."orders" o
LEFT JOIN "rw-qa_etl_testing_db"."customers" c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL
SELECT 'order_items.order_id -> orders.order_id', COUNT(*)
FROM "rw-qa_etl_testing_db"."order_items" oi
LEFT JOIN "rw-qa_etl_testing_db"."orders" o
    ON oi.order_id = o.order_id
WHERE o.order_id IS NULL

UNION ALL
SELECT 'order_items.product_id -> products.product_id', COUNT(*)
FROM "rw-qa_etl_testing_db"."order_items" oi
LEFT JOIN "rw-qa_etl_testing_db"."products" p
    ON oi.product_id = p.product_id
WHERE p.product_id IS NULL

UNION ALL
SELECT 'payments.order_id -> orders.order_id', COUNT(*)
FROM "rw-qa_etl_testing_db"."payments" p
LEFT JOIN "rw-qa_etl_testing_db"."orders" o
    ON p.order_id = o.order_id
WHERE o.order_id IS NULL;
