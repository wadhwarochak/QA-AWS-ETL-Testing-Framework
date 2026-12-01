
-- Retrieve catalog schema for all five tables

SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'rw-qa_etl_testing_db'
ORDER BY table_name, ordinal_position;
