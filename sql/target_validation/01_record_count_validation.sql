
-- Project: QA AWS ETL Testing Framework
-- Validation: Record Count
-- Target: AWS Athena / Glue Data Catalog

SELECT
    'customers' AS table_name,
    COUNT(*) AS total_records
FROM "rw-qa_etl_testing_db"."customers"

UNION ALL

SELECT
    'products',
    COUNT(*)
FROM "rw-qa_etl_testing_db"."products"

UNION ALL

SELECT
    'orders',
    COUNT(*)
FROM "rw-qa_etl_testing_db"."orders"

UNION ALL

SELECT
    'order_items',
    COUNT(*)
FROM "rw-qa_etl_testing_db"."order_items"

UNION ALL

SELECT
    'payments',
    COUNT(*)
FROM "rw-qa_etl_testing_db"."payments";
