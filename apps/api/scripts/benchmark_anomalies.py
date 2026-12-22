from pathlib import Path

import pandas as pd

from app.adapters.site_operations import adapt
from app.analytics.anomalies import ranked
from app.synthetic import Config, generate
from scripts.benchmark_forecast import RESULTS


def main() -> None:
    tables = generate(Config())
    truth = Path(".data/benchmark/ground_truth.csv")
    truth.parent.mkdir(parents=True, exist_ok=True)
    tables.pop("ground_truth").to_csv(truth, index=False)
    data, _, _ = adapt(tables)
    data["ref"] = data.meta.str.get("ref")
    scores = ranked(data, seed=42)
    scores["merged"] = scores.score > 0
    injected = set(pd.read_csv(truth).ref)
    rows = []
    for name in ("robust_zscore", "isolation_forest", "merged"):
        flagged = scores[scores[name]]
        hits = len(set(flagged.ref) & injected)
        rows.append(
            dict(
                source="Synthetic site operations · injected records · seed 42",
                detector=name,
                flagged=len(flagged),
                injected=len(injected),
                true_positives=hits,
                precision=hits / len(flagged) if len(flagged) else None,
                recall=hits / len(injected),
            )
        )
    RESULTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(RESULTS / "anomalies.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
