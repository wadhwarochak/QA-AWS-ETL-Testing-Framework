
import pytest


@pytest.mark.aws
def test_mysql_connection(mysql_connection):

    cursor = mysql_connection.cursor()

    try:
        cursor.execute("SELECT DATABASE()")
        result = cursor.fetchone()

        assert result[0] == "etl_source_db"

    finally:
        cursor.close()
