
import pytest

from etl.extract import EXTRACT_DATE


NULL_CHECKS = [
    ("customers", "customer_id"),
    ("customers", "email"),
    ("products", "product_id"),
    ("orders", "order_id"),
    ("orders", "customer_id"),
    ("order_items", "order_id"),
    ("order_items", "product_id"),
    ("payments", "order_id"),
]


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize(
    "table_name,column_name",
    NULL_CHECKS
)
def test_null_values(
    table_name,
    column_name,
    athena_query
):
    """
    Validate NULL values in critical columns
    for the current ETL extraction date.
    """

    query = f"""
        SELECT COUNT_IF({column_name} IS NULL) AS null_records
        FROM "{table_name}"
        WHERE extract_date = '{EXTRACT_DATE}'
    """

    results = athena_query(query)

    null_count = int(results[0]["null_records"])

    assert null_count == 0, (
        f"\nNULL VALIDATION FAILED"
        f"\nTable        : {table_name}"
        f"\nColumn       : {column_name}"
        f"\nExtract Date : {EXTRACT_DATE}"
        f"\nNULL Records : {null_count:,}"
    )
