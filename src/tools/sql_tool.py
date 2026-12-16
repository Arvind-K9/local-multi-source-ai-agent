from contextlib import closing
import re
import sqlite3
import pandas as pd
from langchain_core.tools import tool
from src.config import SQL_DB_PATH

MAX_ROWS = 50
FORBIDDEN_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA|VACUUM)\b",
    re.IGNORECASE,
)


def _strip_leading_comments(sql: str) -> str:
    cleaned = sql.strip()
    while True:
        if cleaned.startswith("--"):
            newline = cleaned.find("\n")
            cleaned = "" if newline == -1 else cleaned[newline + 1 :].lstrip()
        elif cleaned.startswith("/*"):
            end = cleaned.find("*/")
            if end == -1:
                return ""
            cleaned = cleaned[end + 2 :].lstrip()
        else:
            break
    return cleaned


def _validate_readonly_select(sql_query: str) -> str:
    cleaned = _strip_leading_comments(sql_query)
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()

    if not cleaned:
        raise ValueError("Empty SQL query.")
    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only read-only SELECT or WITH (CTE) queries are allowed.")
    if FORBIDDEN_KEYWORDS.search(cleaned):
        raise ValueError("Write or administrative SQL keywords are not allowed.")

    return cleaned


@tool
def get_sql_schema() -> str:
    """List all tables and their CREATE schemas in the local SQLite database."""
    if not SQL_DB_PATH.exists():
        return f"Database file not found at {SQL_DB_PATH}."
    try:
        with closing(sqlite3.connect(f"file:{SQL_DB_PATH}?mode=ro", uri=True)) as conn:
            df = pd.read_sql_query("SELECT name, sql FROM sqlite_master WHERE type='table';", conn)
        return df.to_markdown(index=False) if not df.empty else "Database has no tables."
    except Exception as e:
        return f"Schema error: {e}"


@tool
def run_sql_query(sql_query: str) -> str:
    """Execute a read-only SELECT or WITH (CTE) SQL query against the local SQLite database."""
    if not SQL_DB_PATH.exists():
        return f"Database file not found at {SQL_DB_PATH}."
    try:
        cleaned_sql = _validate_readonly_select(sql_query)
        bounded_sql = f"SELECT * FROM ({cleaned_sql}) LIMIT {MAX_ROWS + 1};"
        with closing(sqlite3.connect(f"file:{SQL_DB_PATH}?mode=ro", uri=True)) as conn:
            df = pd.read_sql_query(bounded_sql, conn)

        if df.empty:
            return "Query returned 0 rows."

        truncated = len(df) > MAX_ROWS
        table_md = df.head(MAX_ROWS).to_markdown(index=False)
        if truncated:
            return f"{table_md}\n\n*(Showing first {MAX_ROWS} rows; add stricter WHERE filters or aggregations to narrow results.)*"
        return table_md
    except ValueError as ve:
        return f"Error: {ve}"
    except Exception as e:
        return f"SQL execution error: {e}"