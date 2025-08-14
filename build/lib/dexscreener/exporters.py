from __future__ import annotations
from typing import Any, Dict, Iterable

import json, csv
from io import StringIO

try:
    import pandas as pd  # type: ignore
except Exception:
    pd = None  # type: ignore

def dicts_to_csv(rows: Iterable[Dict[str, Any]]) -> str:
    rows = list(rows)
    if not rows: return ""
    headers = sorted({k for r in rows for k in r.keys()})
    buf = StringIO(); w = csv.DictWriter(buf, fieldnames=headers); w.writeheader()
    for r in rows: w.writerow(r)
    return buf.getvalue()

def dicts_to_json(rows: Iterable[Dict[str, Any]], indent: int = 2) -> str:
    return json.dumps(list(rows), indent=indent)

def dicts_to_markdown_table(rows: Iterable[Dict[str, Any]]) -> str:
    rows = list(rows)
    if not rows: return ""
    headers = sorted({k for r in rows for k in r.keys()})
    header_row = "| " + " | ".join(headers) + " |"
    sep_row = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(r.get(h, "")) for h in headers) + " |" for r in rows]
    return "\n".join([header_row, sep_row, *body])

def dicts_to_dataframe(rows: Iterable[Dict[str, Any]]):
    if pd is None:
        raise ImportError("Install pandas with `pip install dexscreener-sdk[data]`.")
    return pd.DataFrame(list(rows))
