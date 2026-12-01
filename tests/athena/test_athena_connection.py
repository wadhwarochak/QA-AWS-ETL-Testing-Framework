
import pytest


@pytest.mark.aws
def test_athena_connection(athena_query):
    """
    Verify that Pytest can execute a SQL query through Athena.
    """

    query = """
        SELECT 1 AS connection_check
    """

    results = athena_query(query)

    assert len(results) == 1
    assert results[0]["connection_check"] == "1"
