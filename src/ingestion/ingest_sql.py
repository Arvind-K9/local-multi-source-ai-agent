import sqlite3
import pandas as pd
from src.config import SPREADSHEET_DIR, SQL_DB_PATH


def ingest_csvs_to_sqlite() -> None:
    SQL_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    csv_files = sorted(SPREADSHEET_DIR.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {SPREADSHEET_DIR}")
        return

    with sqlite3.connect(SQL_DB_PATH) as conn:
        for csv_path in csv_files:
            table_name = csv_path.stem.lower()
            df = pd.read_csv(csv_path)
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            print(f"Loaded {len(df):,} rows into table '{table_name}'")

    print(f"SQLite database ready at: {SQL_DB_PATH}")


if __name__ == "__main__":
    ingest_csvs_to_sqlite()