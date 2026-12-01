
USE etl_source_db;

-- =====================================================
-- TEST 1: RECORD COUNT VALIDATION
-- =====================================================

SELECT 'customers' AS table_name, COUNT(*) AS record_count
FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'payments', COUNT(*) FROM payments;


-- =====================================================
-- TEST 2: DUPLICATE CUSTOMER EMAILS
-- =====================================================

SELECT
    email,
    COUNT(*) AS duplicate_count
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;


-- =====================================================
-- TEST 3: DUPLICATE TRANSACTION REFERENCES
-- =====================================================

SELECT
    transaction_reference,
    COUNT(*) AS duplicate_count
FROM payments
GROUP BY transaction_reference
HAVING COUNT(*) > 1;


-- =====================================================
-- TEST 4: NULL VALIDATION
-- =====================================================

SELECT
    SUM(customer_id IS NULL) AS null_customer_id,
    SUM(first_name IS NULL) AS null_first_name,
    SUM(last_name IS NULL) AS null_last_name,
    SUM(email IS NULL) AS null_email
FROM customers;

SELECT
    SUM(product_id IS NULL) AS null_product_id,
    SUM(product_name IS NULL) AS null_product_name,
    SUM(price IS NULL) AS null_price
FROM products;

SELECT
    SUM(order_id IS NULL) AS null_order_id,
    SUM(customer_id IS NULL) AS null_customer_id,
    SUM(total_amount IS NULL) AS null_total_amount
FROM orders;


-- =====================================================
-- TEST 5: ORPHAN CUSTOMER VALIDATION
-- =====================================================

SELECT COUNT(*) AS orphan_orders
FROM orders o
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- =====================================================
-- TEST 6: ORPHAN PRODUCT VALIDATION
-- =====================================================

SELECT COUNT(*) AS orphan_order_items
FROM order_items oi
LEFT JOIN products p
    ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;


-- =====================================================
-- TEST 7: ORPHAN ORDER ITEM VALIDATION
-- =====================================================

SELECT COUNT(*) AS orphan_items
FROM order_items oi
LEFT JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_id IS NULL;


-- =====================================================
-- TEST 8: ORDER TOTAL RECONCILIATION
-- =====================================================

SELECT COUNT(*) AS mismatched_orders
FROM orders o
JOIN (
    SELECT
        order_id,
        SUM(line_total) AS calculated_total
    FROM order_items
    GROUP BY order_id
) oi
    ON o.order_id = oi.order_id
WHERE o.total_amount <> oi.calculated_total;


-- =====================================================
-- TEST 9: PAYMENT AMOUNT RECONCILIATION
-- =====================================================

SELECT COUNT(*) AS mismatched_payments
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE p.amount <> o.total_amount;


-- =====================================================
-- TEST 10: NEGATIVE VALUE VALIDATION
-- =====================================================

SELECT COUNT(*) AS invalid_product_prices
FROM products
WHERE price <= 0;

SELECT COUNT(*) AS invalid_order_amounts
FROM orders
WHERE total_amount <= 0;

SELECT COUNT(*) AS invalid_order_items
FROM order_items
WHERE quantity <= 0
   OR unit_price <= 0
   OR discount < 0
   OR line_total < 0;


-- =====================================================
-- TEST 11: ORDER ITEM CALCULATION VALIDATION
-- =====================================================

SELECT COUNT(*) AS incorrect_line_totals
FROM order_items
WHERE line_total <>
    ROUND((quantity * unit_price) - discount, 2);


-- =====================================================
-- TEST 12: PAYMENT RECORD VALIDATION
-- =====================================================

SELECT
    payment_status,
    COUNT(*) AS payment_count
FROM payments
GROUP BY payment_status
ORDER BY payment_status;

-- =====================================================
-- END OF SOURCE DATA VALIDATION
-- =====================================================
