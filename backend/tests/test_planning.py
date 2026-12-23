import pandas as pd
import pytest

from app.analytics.optimization import Budget, Channel, Segment, Staffing, budget, workforce
from app.analytics.risk import monte_carlo


@pytest.mark.parametrize("limit", [5, 10, 15, 20, 40])
def test_budget(limit: int) -> None:
    a = Channel(
        name="A",
        minimum=1,
        maximum=12,
        segments=[Segment(rate=4, capacity=5), Segment(rate=1, capacity=10)],
    )
    b = Channel(name="B", minimum=0, maximum=10, segments=[Segment(rate=2, capacity=10)])
    result = budget(Budget(budget=limit, channels=[a, b]))
    assert result.objective >= result.baseline
    assert sum(r.plan for r in result.rows) <= limit
    assert 1 <= result.rows[0].plan <= 12 and 0 <= result.rows[1].plan <= 10
    assert result.objective == 20 + 2 * min(limit - 5, 10) + min(max(limit - 15, 0), 7)
    with pytest.raises(ValueError, match="Minimum"):
        budget(Budget(budget=0, channels=[a]))


def test_workforce() -> None:
    df = pd.DataFrame(
        dict(
            entity=["A", "B"],
            skill=["mason"] * 2,
            worker=["x", "y"],
            occurred_on=[1, 1],
            quantity=[0.5, 0.5],
            amount=[5, 10],
        )
    )
    p = workforce(df, Staffing())
    assert p.objective == 10 and p.baseline == 15
    for key, need in p.requirements.items():
        assert sum(r.plan for r in p.rows if r.name.startswith(key)) == need
    assert sum(r.plan for r in p.rows if r.rate == 10) == 1
    with pytest.raises(ValueError, match="capacity"):
        workforce(df, Staffing(requirements={"A · mason": 3}))


def test_risk() -> None:
    df = pd.DataFrame(
        dict(occurred_on=[1, 2], category=["A", "A"], kind=["cost", "cost"], amount=[5, 5])
    )
    r = monte_carlo(df, 10, budget=50)
    assert r.mean == r.p5 == r.p95 == 50 and r.exceedance == 0 and r.loss is None
    df["amount"] = [5, 10]
    df = pd.concat([df, df.assign(kind="revenue")])
    r = monte_carlo(df, 1, budget=5)
    assert r == monte_carlo(df, 1, budget=5)
    assert r.exceedance == pytest.approx(0.5, abs=0.015) and r.loss == 0
    assert sum(r.counts) == 10000 and r.warning
