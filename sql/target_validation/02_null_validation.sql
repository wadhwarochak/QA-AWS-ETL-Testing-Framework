
-- Validate NULL values in critical columns

SELECT 'customers.customer_id' AS column_name,
       COUNT_IF(customer_id IS NULL) AS null_records
FROM "rw-qa_etl_testing_db"."customers"

UNION ALL
SELECT 'customers.email', COUNT_IF(email IS NULL)
FROM "rw-qa_etl_testing_db"."customers"

UNION ALL
SELECT 'products.product_id', COUNT_IF(product_id IS NULL)
FROM "rw-qa_etl_testing_db"."products"

UNION ALL
SELECT 'orders.order_id', COUNT_IF(order_id IS NULL)
FROM "rw-qa_etl_testing_db"."orders"

UNION ALL
SELECT 'orders.customer_id', COUNT_IF(customer_id IS NULL)
FROM "rw-qa_etl_testing_db"."orders"

UNION ALL
SELECT 'order_items.order_id', COUNT_IF(order_id IS NULL)
FROM "rw-qa_etl_testing_db"."order_items"

UNION ALL
SELECT 'order_items.product_id', COUNT_IF(product_id IS NULL)
FROM "rw-qa_etl_testing_db"."order_items"

UNION ALL
SELECT 'payments.order_id', COUNT_IF(order_id IS NULL)
FROM "rw-qa_etl_testing_db"."payments";
