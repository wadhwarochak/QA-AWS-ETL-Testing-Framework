
import pytest

from etl.extract import TABLES, EXTRACT_DATE


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize("table_name", TABLES)
def test_source_target_record_count(
    table_name,
    mysql_table_count,
    athena_query
):
    """
    Compare MySQL source count against the Athena
    target count for the current extraction date.
    """

    # 1. Get MySQL source count
    source_count = mysql_table_count(table_name)

    # 2. Get Athena target count for this partition
    query = f"""
        SELECT COUNT(*) AS record_count
        FROM {table_name}
        WHERE extract_date = '{EXTRACT_DATE}'
    """

    results = athena_query(query)

    target_count = int(results[0]["record_count"])

    # 3. Compare source and target
    difference = source_count - target_count

    assert source_count == target_count, (
        f"\nRECORD COUNT VALIDATION FAILED"
        f"\nTable         : {table_name}"
        f"\nExtract Date  : {EXTRACT_DATE}"
        f"\nSource Count  : {source_count:,}"
        f"\nTarget Count  : {target_count:,}"
        f"\nDifference    : {difference:,}"
    )
