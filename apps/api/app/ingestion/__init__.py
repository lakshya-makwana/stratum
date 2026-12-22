import csv
from datetime import date
from difflib import get_close_matches
from io import BytesIO
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

import pandas as pd
from openpyxl import load_workbook

from app.core.errors import DomainError

MAJORITY = 0.5
LIMIT = 20 * 1024**2
ALIASES = {
    "occurred_on": ["date", "transaction date", "purchase date"],
    "amount": ["value", "total", "cost"],
    "entity": ["site", "project", "store"],
    "category": ["type", "item"],
    "kind": ["direction"],
    "quantity": ["qty", "units"],
    "unit": ["uom"],
}


def invalid(message: str) -> DomainError:
    return DomainError(422, "invalid_table", message)


def read_table(data: bytes, name: str) -> pd.DataFrame:
    if len(data) > LIMIT:
        raise DomainError(413, "too_large", "Choose a file under 20 MB.")
    try:
        if name.lower().endswith(".csv"):
            reader = csv.reader(
                BytesIO(data).read().decode("utf-8-sig").splitlines(keepends=True), strict=True
            )
            headers = next(reader)
            if len(set(headers)) != len(headers) or any(len(row) > len(headers) for row in reader):
                raise invalid("Use unique headers and check the number of fields in each row.")
            df = pd.read_csv(
                BytesIO(data),
                dtype=str,
                keep_default_na=False,
                skip_blank_lines=False,
                index_col=False,
            )
        elif name.lower().endswith(".xlsx"):
            with ZipFile(BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > LIMIT * 5:
                    raise invalid("Expanded workbook is too large.")
            book = load_workbook(BytesIO(data), read_only=True, data_only=True)
            rows = book.worksheets[0].values
            df = pd.DataFrame(rows, columns=[str(v) for v in next(rows)]).fillna("").astype(str)
            book.close()
        else:
            raise invalid("Choose CSV or XLSX.")
    except (csv.Error, ValueError, KeyError, BadZipFile, StopIteration, ParseError, OSError) as exc:
        raise invalid("Cannot read this file. Check headers and formatting.") from exc
    if df.empty or not df.columns.is_unique:
        raise invalid("Provide unique headers and at least one row.")
    return df


def suggest_mapping(columns: list[str]) -> dict[str, str]:
    return {
        k: c
        for k, aliases in ALIASES.items()
        for c in columns
        if c.lower().strip().replace("_", " ") in [k.replace("_", " "), *aliases]
    }


def apply_mapping(df: pd.DataFrame, m: dict[str, str], dayfirst: bool = False) -> pd.DataFrame:
    if (
        not {"amount", "occurred_on"} <= m.keys()
        or not m.keys() <= ALIASES.keys()
        or not set(m.values()) <= set(df.columns)
        or len(set(m.values())) != len(m)
    ):
        raise invalid("Map date and amount, using each column once.")
    d = df[list(m.values())].copy()
    d.columns = list(m)
    for key, default in {
        "entity": "All",
        "category": "Uncategorised",
        "kind": "cost",
        "quantity": "",
        "unit": "",
    }.items():
        if key not in d:
            d[key] = default
        d[key] = (
            d[key].astype(str).str.strip().str.replace(r"\s+", " ", regex=True).replace("", default)
        )
    for key in ["category", "entity"]:
        d[key] = d[key].str.title()
    d["kind"] = d.kind.str.lower()
    d["occurred_on"] = (
        pd.to_datetime(d.occurred_on, format="mixed", errors="coerce", dayfirst=dayfirst, utc=True)
        .dt.tz_localize(None)
        .dt.normalize()
    )
    d["amount"] = pd.to_numeric(d.amount, errors="coerce").round(2)
    d["quantity"] = pd.to_numeric(d.quantity, errors="coerce")
    return d


def check_quality(d: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    cats = sorted(d.category.unique())
    merges = {
        c: match[0]
        for i, c in enumerate(cats)
        if (match := get_close_matches(c, cats[:i], 1, 0.84))
    }
    failures = {
        "Invalid date": d.occurred_on.isna(),
        "Missing or invalid amount": d.amount.isna() | (d.amount.abs() >= 10**12),
        "Negative amount": d.amount < 0,
        "Zero amount": d.amount == 0,
        "Unknown kind": ~d.kind.isin(["cost", "revenue"]),
        "Future date": d.occurred_on > pd.Timestamp(date.today()),
    }
    warnings = {
        "Possible duplicate": d.duplicated(
            ["occurred_on", "entity", "category", "amount", "quantity"]
        ),
        "Similar categories": d.category.isin(merges),
    }
    checks = []
    for label, mask in {**failures, **warnings}.items():
        ids = (d.index[mask] + 2).tolist()
        checks.append(
            dict(
                label=label,
                count=len(ids),
                severity=("fail" if label in failures else "warn") if ids else "pass",
                examples=ids[:5],
            )
        )
    bad = pd.DataFrame(failures).any(axis=1)
    return d[~bad], dict(
        checks=checks,
        rejected=(d.index[bad] + 2).tolist(),
        accepted=int((~bad).sum()),
        merges=merges,
    )


def capabilities(d: pd.DataFrame, plans: bool = False) -> dict[str, bool | int]:
    costs = d[d.kind == "cost"]
    return dict(
        has_revenue=bool(d.kind.eq("revenue").any()),
        has_quantity=bool(costs.quantity.notna().mean() > MAJORITY),
        has_plans=plans,
        history_days=int((d.occurred_on.max() - d.occurred_on.min()).days),
        entity_count=int(d.entity.nunique()),
    )
