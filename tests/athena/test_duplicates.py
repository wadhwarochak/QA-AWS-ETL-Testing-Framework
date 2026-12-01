
import pytest

from etl.extract import EXTRACT_DATE


DUPLICATE_CHECKS = [
    ("customers", "customer_id"),
    ("customers", "email"),
    ("products", "product_id"),
    ("orders", "order_id"),
    ("payments", "order_id"),
]


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize(
    "table_name,column_name",
    DUPLICATE_CHECKS
)
def test_duplicate_business_keys(
    table_name,
    column_name,
    athena_query
):
    """
    Detect duplicate business keys in the
    current ETL extraction date partition.
    """

    query = f"""
        SELECT COUNT(*) AS duplicate_groups
        FROM (
            SELECT {column_name}
            FROM "{table_name}"
            WHERE extract_date = '{EXTRACT_DATE}'
            GROUP BY {column_name}
            HAVING COUNT(*) > 1
        )
    """

    results = athena_query(query)

    duplicate_count = int(results[0]["duplicate_groups"])

    assert duplicate_count == 0, (
        f"\nDUPLICATE VALIDATION FAILED"
        f"\nTable            : {table_name}"
        f"\nColumn           : {column_name}"
        f"\nExtract Date     : {EXTRACT_DATE}"
        f"\nDuplicate Groups : {duplicate_count:,}"
    )
