
import pytest

from etl.extract import EXTRACT_DATE


RELATIONSHIPS = [
    {
        "child_table": "orders",
        "child_column": "customer_id",
        "parent_table": "customers",
        "parent_column": "customer_id",
    },
    {
        "child_table": "order_items",
        "child_column": "order_id",
        "parent_table": "orders",
        "parent_column": "order_id",
    },
    {
        "child_table": "order_items",
        "child_column": "product_id",
        "parent_table": "products",
        "parent_column": "product_id",
    },
    {
        "child_table": "payments",
        "child_column": "order_id",
        "parent_table": "orders",
        "parent_column": "order_id",
    },
]


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize("relationship", RELATIONSHIPS)
def test_referential_integrity(relationship, athena_query):
    """
    Identify orphan records in the current ETL partition.
    """

    child_table = relationship["child_table"]
    child_column = relationship["child_column"]
    parent_table = relationship["parent_table"]
    parent_column = relationship["parent_column"]

    query = f"""
        SELECT COUNT(*) AS orphan_records
        FROM "{child_table}" child
        LEFT JOIN "{parent_table}" parent
            ON child."{child_column}" = parent."{parent_column}"
            AND parent.extract_date = '{EXTRACT_DATE}'
        WHERE child.extract_date = '{EXTRACT_DATE}'
          AND child."{child_column}" IS NOT NULL
          AND parent."{parent_column}" IS NULL
    """

    results = athena_query(query)

    orphan_count = int(results[0]["orphan_records"])

    assert orphan_count == 0, (
        f"\nREFERENTIAL INTEGRITY FAILED"
        f"\nRelationship : "
        f"{child_table}.{child_column} -> "
        f"{parent_table}.{parent_column}"
        f"\nExtract Date : {EXTRACT_DATE}"
        f"\nOrphan Rows  : {orphan_count:,}"
    )
