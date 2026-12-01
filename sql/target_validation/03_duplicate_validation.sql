
-- Validate duplicate business keys

SELECT 'customers.customer_id' AS check_name, COUNT(*) AS duplicate_groups
FROM (
    SELECT customer_id
    FROM "rw-qa_etl_testing_db"."customers"
    GROUP BY customer_id HAVING COUNT(*) > 1
)

UNION ALL
SELECT 'customers.email', COUNT(*)
FROM (
    SELECT email
    FROM "rw-qa_etl_testing_db"."customers"
    GROUP BY email HAVING COUNT(*) > 1
)

UNION ALL
SELECT 'products.product_id', COUNT(*)
FROM (
    SELECT product_id
    FROM "rw-qa_etl_testing_db"."products"
    GROUP BY product_id HAVING COUNT(*) > 1
)

UNION ALL
SELECT 'orders.order_id', COUNT(*)
FROM (
    SELECT order_id
    FROM "rw-qa_etl_testing_db"."orders"
    GROUP BY order_id HAVING COUNT(*) > 1
)

UNION ALL
SELECT 'payments.order_id', COUNT(*)
FROM (
    SELECT order_id
    FROM "rw-qa_etl_testing_db"."payments"
    GROUP BY order_id HAVING COUNT(*) > 1
);
