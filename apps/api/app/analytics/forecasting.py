from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import partial

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from sklearn.ensemble import HistGradientBoostingRegressor  # type: ignore[import-untyped]
from threadpoolctl import threadpool_limits  # type: ignore[import-untyped]

from app.schemas.analysis import Point
from app.schemas.predictions import ComparisonRow, Estimate, Fold, Forecast, Interval

type Array = NDArray[np.float64]
type Series = pd.Series[float]
type Predictor = Callable[[Series, int], Array]
MIN_DAYS = 56
SHORT_HISTORY = 120
MIN_STEP_FOLDS = 5
MAX_FOLDS = 8
WEEK = 7
YEAR_WEEKS = 52


def naive(train: Series, horizon: int) -> Array:
    return np.full(horizon, train.iloc[-1], dtype=float)


def seasonal_naive(train: Series, horizon: int, *, period: int = WEEK) -> Array:
    return np.resize(train.to_numpy(dtype=float)[-period:], horizon)


def moving_average(train: Series, horizon: int) -> Array:
    return np.full(horizon, train.tail(WEEK).mean(), dtype=float)


def future(train: Series, horizon: int) -> pd.DatetimeIndex:
    dates = pd.DatetimeIndex(train.index)
    return pd.date_range(dates[-1], periods=horizon + 1, freq=dates[-1] - dates[-2])[1:]


def linear_calendar(train: Series, horizon: int) -> Array:
    dates = pd.DatetimeIndex(train.index.append(future(train, horizon)))
    x = np.column_stack((np.arange(len(dates)), np.eye(WEEK)[dates.day_of_week]))
    coef = np.linalg.lstsq(x[: len(train)], train.to_numpy(dtype=float), rcond=None)[0]
    return np.asarray(x[len(train) :] @ coef, dtype=float)


def gradient_boosting(train: Series, horizon: int, *, seed: int) -> Array:
    dates = pd.DatetimeIndex(train.index.append(future(train, horizon)))
    calendar = np.column_stack((dates.day_of_week, dates.month, np.arange(len(dates))))
    lag = min(WEEK, len(train) // 2)
    y = train.to_numpy(dtype=float)
    x = np.column_stack((calendar[lag : len(y)], y[lag - 1 : -1], y[:-lag]))
    model = HistGradientBoostingRegressor(
        random_state=seed,
        max_iter=40,
        max_leaf_nodes=12,
        min_samples_leaf=max(2, min(20, len(x) // 8)),
        early_stopping=False,
    )
    model.fit(x, y[lag:])
    # During a fold the only available future lags are earlier predictions.
    values = y.tolist()
    for day in calendar[len(y) :]:
        values.append(float(model.predict([[*day, values[-1], values[-lag]]])[0]))
    return np.asarray(values[-horizon:], dtype=float)


def windows(series: Series, horizon: int, minimum: int = 28) -> Iterator[tuple[Series, Series]]:
    folds = min(MAX_FOLDS, (len(series) - minimum) // horizon)
    for i in range(folds, 0, -1):
        stop = len(series) - i * horizon
        yield series.iloc[:stop], series.iloc[stop : stop + horizon]


def errors(train: Series, actual: Series, residual: Array) -> Fold:
    scale = float(np.abs(np.diff(train.to_numpy(dtype=float))).mean())
    mae = float(np.abs(residual).mean())
    y = actual.to_numpy(dtype=float)
    return Fold(
        train_end=pd.Timestamp(train.index[-1]).date(),
        start=pd.Timestamp(actual.index[0]).date(),
        end=pd.Timestamp(actual.index[-1]).date(),
        mae=mae,
        rmse=float(np.sqrt(np.mean(residual**2))),
        mase=mae / scale if scale else None,
        mape=float(np.abs(residual / y).mean() * 100) if np.all(y) else None,
    )


def complete_mean(values: list[float | None]) -> float | None:
    return None if None in values else float(np.mean(np.asarray(values, dtype=float)))


@dataclass
class Validation:
    row: ComparisonRow
    residuals: Array


def validate(name: str, predict: Predictor, splits: list[tuple[Series, Series]]) -> Validation:
    residuals = []
    folds = []
    for train, actual in splits:
        residual = actual.to_numpy(dtype=float) - predict(train, len(actual))
        folds.append(errors(train, actual, residual))
        residuals.append(residual)
    matrix = np.stack(residuals)
    return Validation(
        ComparisonRow(
            model=name,
            folds=folds,
            mae=float(np.abs(matrix).mean()),
            rmse=float(np.sqrt(np.mean(matrix**2))),
            mase=complete_mean([f.mase for f in folds]),
            mape=complete_mean([f.mape for f in folds]),
        ),
        matrix,
    )


def choose(rows: list[ComparisonRow]) -> str:
    baseline = next(r for r in rows if r.model == "naive")
    best = min(rows, key=lambda r: r.mae)
    if (
        best.mae < baseline.mae
        and best.mase is not None
        and baseline.mase is not None
        and best.mase < baseline.mase
    ):
        return best.model
    return baseline.model


def estimates(dates: pd.DatetimeIndex, values: Array, residuals: Array) -> list[Estimate]:
    axis = 0 if len(residuals) >= MIN_STEP_FOLDS else None
    lo, hi = np.quantile(residuals, [0.1, 0.9], axis=axis)
    return [
        Estimate(day=d.date(), amount=float(p), lower=float(a), upper=float(b))
        for d, p, a, b in zip(
            dates, values.round(2), (values + lo).round(2), (values + hi).round(2), strict=True
        )
    ]


def predictors(frequency: Interval, size: int, seed: int) -> dict[str, Predictor]:
    period = WEEK if frequency == "daily" else YEAR_WEEKS
    models: dict[str, Predictor] = {
        "naive": naive,
        "moving_average": moving_average,
        "linear_calendar": linear_calendar,
        "gradient_boosting": partial(gradient_boosting, seed=seed),
    }
    if size >= 2 * period:
        models["seasonal_naive"] = partial(seasonal_naive, period=period)
    return models


def forecast(
    series: Series,
    horizon: int = 14,
    *,
    seed: int = 42,
    frequency: Interval = "daily",
    currency: str = "INR",
) -> Forecast:
    splits = list(windows(series, horizon, 28 if frequency == "daily" else 4))
    if not splits:
        raise ValueError("Insufficient history for a training and validation window.")
    models = predictors(frequency, len(splits[0][0]), seed)
    with threadpool_limits(limits=1):
        results = {k: validate(k, v, splits) for k, v in models.items()}
        rows = [v.row for v in results.values()]
        chosen = choose(rows)
        values = models[chosen](series, horizon)
    mode = "per step" if len(splits) >= MIN_STEP_FOLDS else "pooled"
    verdict = (
        "No model improved on the naive baseline."
        if chosen == "naive"
        else "The selected model beat the naive baseline on both MAE and MASE."
    )
    return Forecast(
        currency=currency,
        frequency=frequency,
        chosen=chosen,
        verdict=verdict,
        interval_method=(
            f"Empirical interval from validation residuals ({mode}, 10th–90th percentiles)"
        ),
        history=[
            Point(day=d.date(), amount=round(float(v), 2))
            for d, v in zip(pd.DatetimeIndex(series.index), series, strict=True)
        ],
        forecast=estimates(future(series, horizon), values, results[chosen].residuals),
        models=rows,
    )
