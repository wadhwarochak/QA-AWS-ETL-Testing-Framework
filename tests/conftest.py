
import pytest

from etl.extract import get_mysql_connection
from aws.athena.athena_client import AthenaClient


@pytest.fixture(scope="session")
def mysql_connection():
    """Create one MySQL connection for the test session."""

    connection = get_mysql_connection()

    yield connection

    if connection and connection.is_connected():
        connection.close()


@pytest.fixture(scope="session")
def athena_client():
    """Create one Athena client for the test session."""

    return AthenaClient()


@pytest.fixture(scope="session")
def athena_query(athena_client):
    """Reusable Athena SQL execution fixture."""

    def execute(query):
        return athena_client.execute_and_fetch(query)

    return execute


@pytest.fixture(scope="session")
def mysql_table_count(mysql_connection):
    """Get record counts from approved MySQL tables."""

    allowed_tables = {
        "customers",
        "products",
        "orders",
        "order_items",
        "payments"
    }

    def get_count(table_name):

        if table_name not in allowed_tables:
            raise ValueError(f"Unsupported table: {table_name}")

        cursor = mysql_connection.cursor()

        try:
            cursor.execute(
                f"SELECT COUNT(*) FROM `{table_name}`"
            )

            return cursor.fetchone()[0]

        finally:
            cursor.close()

    return get_count






def pytest_html_report_title(report):
    report.title = "QA AWS ETL Testing Framework - Execution Report"


def pytest_metadata(metadata):
    metadata["Project"] = "QA AWS ETL Testing Framework"
    metadata["Test Environment"] = "AWS - ap-south-1"
    metadata["Source Database"] = "MySQL - etl_source_db"
    metadata["Target Platform"] = "AWS Glue + Athena"
    metadata["Framework"] = "Python + Pytest"
