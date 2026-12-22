from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest  # type: ignore[import-untyped]

from app.schemas.predictions import Anomalies, Detector, Flag

MIN_GROUP = 14
Z_THRESHOLD = 3.5
GROUP = ["entity", "category"]


def robust_zscore(df: pd.DataFrame) -> pd.DataFrame:
    sizes = df.groupby(GROUP).amount.transform("size")
    data = df[sizes >= MIN_GROUP].copy()
    data["group_size"] = sizes.loc[data.index]
    data["median"] = data.groupby(GROUP).amount.transform("median")
    delta = data.amount - data["median"]
    mad = delta.abs().groupby([data.entity, data.category]).transform("median")
    data["zscore"] = 0.6745 * delta / mad.where(mad > 0)
    data["robust_zscore"] = data.zscore.abs().ge(Z_THRESHOLD)
    return data


def isolation_forest(data: pd.DataFrame, seed: int) -> pd.DataFrame:
    features = data[["amount", "zscore"]].copy()
    features["weekday"] = data.occurred_on.dt.day_of_week
    if "quantity" in data and data.quantity.notna().any():
        features["quantity"] = data.quantity
        features["price"] = data.amount / data.quantity.where(data.quantity > 0)
    features = features.replace([np.inf, -np.inf], np.nan)
    features = features.fillna(features.median()).fillna(0)
    forest = IsolationForest(contamination=0.02, random_state=seed, n_jobs=1)
    forest.fit(features)
    scores = forest.score_samples(features)
    return data.assign(forest_score=-scores, isolation_forest=scores < forest.offset_)


def ranked(df: pd.DataFrame, seed: int) -> pd.DataFrame:
    eligible = robust_zscore(df)
    if eligible.empty:
        return eligible
    data = isolation_forest(eligible, seed)
    # Rank on a shared percentile scale because the raw detector scores differ.
    z = data.zscore.abs().rank(pct=True).where(data.robust_zscore, 0)
    forest = data.forest_score.rank(pct=True).where(data.isolation_forest, 0)
    data["score"] = np.maximum(z, forest) * 100
    return data.sort_values("score", ascending=False, kind="stable")


def describe(row: dict[str, Any]) -> Flag:
    detectors: list[Detector] = []
    if row["robust_zscore"]:
        detectors.append("robust_zscore")
    if row["isolation_forest"]:
        detectors.append("isolation_forest")
    amount, median = row["amount"], row["median"]
    reason = (
        f"{amount:,.2f} is {amount / median:.2f}× the median of {median:,.2f} "
        f"for {row['entity']} / {row['category']}."
    )
    if row["isolation_forest"]:
        reason += f" Forest score {row['forest_score']:.3f}."
    return Flag.model_validate(dict(row, detectors=detectors, reason=reason))


def detect(  # noqa: PLR0913
    df: pd.DataFrame,
    seed: int = 42,
    *,
    detector: Detector | None = None,
    limit: int = 50,
    offset: int = 0,
    currency: str = "INR",
) -> Anomalies:
    data = ranked(df, seed)
    if data.empty:
        return Anomalies(currency=currency, eligible=0, total=0, flags=[])
    flags = data[data[detector] if detector else data.score > 0]
    page = flags.iloc[offset : offset + limit].astype(object)
    rows = page.where(page.notna(), None).to_dict("records")
    return Anomalies(
        currency=currency,
        eligible=len(data),
        total=len(flags),
        flags=[describe({str(k): v for k, v in row.items()}) for row in rows],
    )
