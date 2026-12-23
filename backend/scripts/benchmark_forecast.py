from pathlib import Path

import pandas as pd

from app.adapters.site_operations import adapt
from app.analytics.forecasting import forecast
from app.synthetic import Config, generate
from scripts.fetch_public_data import m5

RESULTS = Path(__file__).resolve().parents[2] / "docs/results"


def benchmark(source: str, df: pd.DataFrame) -> list[dict[str, object]]:
    daily = df.groupby("occurred_on").amount.sum().asfreq("D", fill_value=0)
    report = forecast(daily, seed=42)
    baseline = next(r.mae for r in report.models if r.model == "naive")
    return [
        dict(
            source=source,
            model=r.model,
            selected=r.model == report.chosen,
            start=daily.index[0].date(),
            end=daily.index[-1].date(),
            folds=len(r.folds),
            horizon_days=len(report.forecast),
            mae=r.mae,
            rmse=r.rmse,
            mase=r.mase,
            mae_minus_naive=r.mae - baseline,
        )
        for r in report.models
    ]


def main() -> None:
    data, _, _ = adapt(generate(Config()))
    rows = benchmark("Public M5 · first 100 item-store series · units", m5())
    rows += benchmark("Synthetic site operations · seed 42 · INR", data[data.kind == "cost"])
    RESULTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(RESULTS / "forecast.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
