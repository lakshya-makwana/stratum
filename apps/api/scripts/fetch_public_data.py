from itertools import islice
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import pandas as pd
from openpyxl import load_workbook


def retail() -> pd.DataFrame:
    path = Path(".data/retail.zip")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        urlretrieve("https://archive.ics.uci.edu/static/public/352/online+retail.zip", path)
    with ZipFile(path) as z, z.open("Online Retail.xlsx") as f:
        book = load_workbook(f, read_only=True, data_only=True)
        rows = book.worksheets[0].values
        headers = list(next(rows))
        df = pd.DataFrame(list(islice(rows, 5000)), columns=headers)
        book.close()
    sales = df[(df.Quantity > 0) & (df.UnitPrice > 0)]
    return pd.DataFrame(
        dict(
            occurred_on=sales.InvoiceDate,
            amount=sales.Quantity * sales.UnitPrice,
            quantity=sales.Quantity,
            category="Sales",
            entity=sales.Country,
            kind="revenue",
        )
    ).reset_index(drop=True)


def m5() -> pd.DataFrame:
    """Daily units sold across the first 100 M5 item-store series."""
    path = Path(".data/m5.zip")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        url = "https://raw.githubusercontent.com/Nixtla/m5-forecasts/main/datasets/m5.zip"
        temp = path.with_suffix(".part")
        urlretrieve(url, temp)
        temp.replace(path)
    with ZipFile(path) as archive:
        with archive.open("sales_train_validation.csv") as sales:
            series = pd.read_csv(sales, nrows=100).filter(regex=r"^d_\d+$").sum()
        with archive.open("calendar.csv") as calendar:
            dates = pd.read_csv(calendar, parse_dates=["date"])
            dates.index = pd.Index([f"d_{i + 1}" for i in range(len(dates))])
    return pd.DataFrame(dict(occurred_on=dates.loc[series.index, "date"], amount=series))
