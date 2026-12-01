
-- Validate order, item and payment amounts

SELECT 'order_total_vs_items' AS validation,
       COUNT(*) AS failed_records
FROM (
    SELECT o.order_id, o.total_amount
    FROM "rw-qa_etl_testing_db"."orders" o
    JOIN "rw-qa_etl_testing_db"."order_items" oi
      ON o.order_id = oi.order_id
    GROUP BY o.order_id, o.total_amount
    HAVING ABS(o.total_amount - SUM(oi.line_total)) > 0.01
)

UNION ALL
SELECT 'order_total_vs_payment', COUNT(*)
FROM (
    SELECT o.order_id
    FROM "rw-qa_etl_testing_db"."orders" o
    JOIN "rw-qa_etl_testing_db"."payments" p
      ON o.order_id = p.order_id
    WHERE ABS(o.total_amount - p.amount) > 0.01
)

UNION ALL
SELECT 'gross_vs_net_amount', COUNT(*)
FROM "rw-qa_etl_testing_db"."order_items"
WHERE ABS(gross_amount - (net_amount + discount)) > 0.01;
