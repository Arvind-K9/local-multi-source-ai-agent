import pytest

from src.tools.spreadsheet_tool import inspect_spreadsheet, query_spreadsheet
from src.tools.sql_tool import get_sql_schema, run_sql_query


def test_get_sql_schema_lists_expected_tables():
    output = get_sql_schema.invoke({})
    assert "canadian_customers" in output
    assert "canadian_opportunities" in output
    assert "canadian_orders" in output


def test_run_sql_query_returns_orders_count():
    output = run_sql_query.invoke({"sql_query": "SELECT COUNT(*) AS row_count FROM canadian_orders;"})
    assert "800" in output


@pytest.mark.parametrize(
    "bad_query",
    [
        "DELETE FROM canadian_orders;",
        "DROP TABLE canadian_orders;",
        "UPDATE canadian_orders SET order_amount = 0;",
    ],
)
def test_run_sql_query_blocks_non_select(bad_query: str):
    output = run_sql_query.invoke({"sql_query": bad_query})
    assert "Only read-only SELECT or WITH (CTE) queries are allowed" in output


def test_run_sql_query_supports_cte():
    cte_sql = """
    WITH category_totals AS (
        SELECT category, SUM(order_amount) AS total_amount
        FROM canadian_orders
        GROUP BY category
    )
    SELECT category, total_amount FROM category_totals ORDER BY total_amount DESC;
    """
    output = run_sql_query.invoke({"sql_query": cte_sql})
    assert "Software" in output
    assert ("3567500" in output) or ("3.5675e+06" in output)


def test_inspect_and_query_spreadsheet():
    info = inspect_spreadsheet.invoke({"filename": "canadian_orders.csv"})
    assert "800" in info
    assert "order_amount" in info

    summary = query_spreadsheet.invoke(
        {
            "filename": "canadian_orders.csv",
            "python_pandas_code": "result = round(df['order_amount'].sum(), 2)",
        }
    )
    assert "6378700" in summary or "6,378,700" in summary
 