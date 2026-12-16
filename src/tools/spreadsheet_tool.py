from pathlib import Path
import numpy as np
import pandas as pd
from langchain_core.tools import tool
from src.config import SPREADSHEET_DIR

SAFE_BUILTINS = {
    "abs": abs,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


def _resolve_spreadsheet_path(filename: str) -> Path:
    candidate = Path(filename)
    if candidate.is_absolute() and candidate.exists():
        return candidate

    search_roots = [
        SPREADSHEET_DIR,
        SPREADSHEET_DIR.parent,
        Path.cwd(),
    ]
    for root in search_roots:
        target = root / filename
        if target.exists():
            return target
    return candidate


def _load_spreadsheet(filename: str) -> pd.DataFrame:
    path = _resolve_spreadsheet_path(filename)
    if not path.exists():
        raise FileNotFoundError(
            f"Spreadsheet not found: {filename} (looked in {SPREADSHEET_DIR})"
        )
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    raise ValueError(f"Unsupported spreadsheet format '{suffix}'. Use .csv, .xlsx, or .xls.")


@tool
def inspect_spreadsheet(filename: str) -> str:
    """Inspect column names, data types, row count, and sample rows for a CSV or Excel file."""
    try:
        df = _load_spreadsheet(filename)
        dtypes_info = "\n".join(f"- `{col}`: {dtype}" for col, dtype in df.dtypes.items())
        sample_md = df.head(5).to_markdown(index=False)
        return (
            f"**File:** `{filename}`\n"
            f"**Shape:** {df.shape[0]} rows × {df.shape[1]} columns\n\n"
            f"**Columns & Dtypes:**\n{dtypes_info}\n\n"
            f"**Sample Rows (first 5):**\n{sample_md}"
        )
    except Exception as e:
        return f"Spreadsheet inspection error: {e}"


@tool
def query_spreadsheet(filename: str, python_pandas_code: str) -> str:
    """Run a Python/pandas snippet against `df` (loaded from `filename`) and assign output to `result`."""
    try:
        df = _load_spreadsheet(filename).copy()
        safe_globals = {
            "__builtins__": SAFE_BUILTINS,
            "pd": pd,
            "np": np,
        }
        local_ns = {"df": df, "result": None}
        exec(python_pandas_code, safe_globals, local_ns)
        result = local_ns.get("result")

        if result is None:
            return "Execution succeeded, but `result` was `None`. Assign your output to `result`."
        if isinstance(result, pd.DataFrame):
            if result.empty:
                return "Result DataFrame is empty (0 rows)."
            if len(result) > 50:
                return f"{result.head(50).to_markdown(index=False)}\n\n*(Showing first 50 of {len(result)} rows.)*"
            return result.to_markdown(index=False)
        if isinstance(result, pd.Series):
            return result.to_frame(name=result.name or "value").head(50).to_markdown()
        return str(result)
    except Exception as e:
        return f"Spreadsheet query error: {e}"