
import pytest

from etl.extract import EXTRACT_DATE


FINANCIAL_CHECKS = [
    {
        "name": "order_total_vs_items",
        "description": "Order total versus sum of item line totals",
        "sql": f"""
            SELECT COUNT(*) AS failed_records
            FROM (
                SELECT o.order_id, o.total_amount
                FROM orders o
                JOIN order_items oi
                    ON o.order_id = oi.order_id
                    AND oi.extract_date = '{EXTRACT_DATE}'
                WHERE o.extract_date = '{EXTRACT_DATE}'
                GROUP BY o.order_id, o.total_amount
                HAVING ABS(
                    o.total_amount - SUM(oi.line_total)
                ) > 0.01
            )
        """
    },
    {
        "name": "order_total_vs_payment",
        "description": "Order total versus payment amount",
        "sql": f"""
            SELECT COUNT(*) AS failed_records
            FROM orders o
            JOIN payments p
                ON o.order_id = p.order_id
                AND p.extract_date = '{EXTRACT_DATE}'
            WHERE o.extract_date = '{EXTRACT_DATE}'
              AND ABS(o.total_amount - p.amount) > 0.01
        """
    },
    {
        "name": "gross_vs_net_amount",
        "description": "Gross amount versus net amount plus discount",
        "sql": f"""
            SELECT COUNT(*) AS failed_records
            FROM order_items
            WHERE extract_date = '{EXTRACT_DATE}'
              AND ABS(
                  gross_amount - (net_amount + discount)
              ) > 0.01
        """
    }
]


@pytest.mark.aws
@pytest.mark.athena
@pytest.mark.data_quality
@pytest.mark.parametrize("check", FINANCIAL_CHECKS)
def test_financial_reconciliation(check, athena_query):
    """
    Validate financial consistency in the current ETL batch.
    """

    results = athena_query(check["sql"])

    failed_records = int(results[0]["failed_records"])

    assert failed_records == 0, (
        f"\nFINANCIAL RECONCILIATION FAILED"
        f"\nValidation    : {check['name']}"
        f"\nDescription   : {check['description']}"
        f"\nExtract Date  : {EXTRACT_DATE}"
        f"\nFailed Records: {failed_records:,}"
    )
