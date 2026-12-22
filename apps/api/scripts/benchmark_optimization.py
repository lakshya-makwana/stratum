import json
from pathlib import Path
from time import perf_counter

from app.adapters.site_operations import adapt
from app.analytics.optimization import Budget, Channel, Segment, Staffing, budget, workforce
from app.analytics.risk import monte_carlo
from app.synthetic import Config, generate

df, _, _ = adapt(generate(Config()))
labor = df[df.category == "Labour"].copy()
for field in ("worker", "skill"):
    labor[field] = labor.meta.map(lambda row, key=field: row[key])
crew = workforce(labor, Staffing())
example = Budget(
    budget=100,
    channels=[
        Channel(
            name=name,
            minimum=0,
            maximum=100,
            segments=[Segment(capacity=60, rate=rate), Segment(capacity=40, rate=1)],
        )
        for name, rate in [("A", 4), ("B", 2)]
    ],
)
allocation = budget(example)
start = perf_counter()
risk = monte_carlo(df, 30)
elapsed = perf_counter() - start
data = {
    "synthetic_records": len(df),
    "days": risk.days,
    "simulations": 10000,
    "horizon": 30,
    "seconds": elapsed,
    "assumptions": example.model_dump(),
    "budget": allocation.model_dump(exclude={"rows"}),
    "workforce": crew.model_dump(exclude={"rows", "requirements"}),
}
Path("../../docs/results/planning.json").write_text(json.dumps(data, indent=2) + "\n")
