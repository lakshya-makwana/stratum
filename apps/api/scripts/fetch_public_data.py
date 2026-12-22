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
