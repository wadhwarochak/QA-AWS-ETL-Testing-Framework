
import pytest

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
    "payments",
]

# Columns intentionally generated or added by the ETL process.
ADDITIONAL_TARGET_COLUMNS = {
    "customers": {"extract_date"},
    "products": {"extract_date"},
    "orders": {"extract_date"},
    "payments": {"extract_date"},
    "order_items": {
        "gross_amount",
        "net_amount",
        "extract_date",
    },
}


def normalize_mysql_type(data_type):
    """Map MySQL data types to their expected Athena equivalents."""

    data_type = data_type.lower()

    type_mapping = {
        "int": "bigint",
        "integer": "bigint",
        "tinyint": "boolean",
        "datetime": "timestamp",
        "timestamp": "timestamp",
        "varchar": "varchar",
        "text": "varchar",
        "decimal": "decimal",
    }

    return type_mapping.get(data_type, data_type)


def normalize_athena_type(data_type):
    """Remove precision details where only the base type matters."""

    data_type = data_type.lower()

    if data_type.startswith("decimal"):
        return "decimal"

    if data_type.startswith("timestamp"):
        return "timestamp"

    return data_type


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize("table_name", TABLES)
def test_source_target_schema(
    table_name,
    mysql_connection,
    athena_query,
):
    # 1. Retrieve MySQL source schema.
    cursor = mysql_connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                COLUMN_NAME,
                DATA_TYPE,
                ORDINAL_POSITION
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
            """,
            (table_name,),
        )

        source_columns = cursor.fetchall()

    finally:
        cursor.close()

    assert source_columns, (
        f"No source columns found for table: {table_name}"
    )

    # 2. Retrieve Athena target schema.
    query = f"""
        SELECT
            column_name,
            data_type,
            ordinal_position
        FROM information_schema.columns
        WHERE table_schema = 'rw-qa_etl_testing_db'
          AND table_name = '{table_name}'
        ORDER BY ordinal_position
    """

    target_columns = athena_query(query)

    assert target_columns, (
        f"No Athena columns found for table: {table_name}"
    )

    # 3. Compare source and target column names.
    source_names = [
        row["COLUMN_NAME"].lower()
        for row in source_columns
    ]

    target_names = [
        row["column_name"].lower()
        for row in target_columns
    ]

    expected_additional = ADDITIONAL_TARGET_COLUMNS[table_name]

    expected_target_names = (
        set(source_names) | expected_additional
    )

    actual_target_names = set(target_names)

    missing_columns = (
        expected_target_names - actual_target_names
    )

    unexpected_columns = (
        actual_target_names - expected_target_names
    )

    assert not missing_columns, (
        f"{table_name}: Missing target columns: "
        f"{sorted(missing_columns)}"
    )

    assert not unexpected_columns, (
        f"{table_name}: Unexpected target columns: "
        f"{sorted(unexpected_columns)}"
    )

    # 4. Verify original source column order is preserved.
    actual_source_order = [
        name for name in target_names
        if name in set(source_names)
    ]

    assert actual_source_order == source_names, (
        f"{table_name}: Source column order mismatch. "
        f"Expected: {source_names}; "
        f"Actual: {actual_source_order}"
    )

    # 5. Compare source and target data types.
    target_type_map = {
        row["column_name"].lower():
        normalize_athena_type(row["data_type"])
        for row in target_columns
    }

    type_mismatches = []

    for column in source_columns:
        column_name = column["COLUMN_NAME"].lower()

        expected_type = normalize_mysql_type(
            column["DATA_TYPE"]
        )

        actual_type = target_type_map[column_name]

        if expected_type != actual_type:
            type_mismatches.append(
                {
                    "column": column_name,
                    "source_type": column["DATA_TYPE"],
                    "expected_target_type": expected_type,
                    "actual_target_type": actual_type,
                }
            )

    assert not type_mismatches, (
        f"{table_name}: Data type mismatches: "
        f"{type_mismatches}"
    )
