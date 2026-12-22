from dataclasses import dataclass

import numpy as np
import pandas as pd

SUNDAY = 6
AUGUST = 8


@dataclass(frozen=True)
class Config:
    seed: int = 42
    workers: int = 50
    sites: int = 7
    days: int = 730
    anomaly_rate: float = 0.016


def generate(config: Config) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(config.seed)
    dates = pd.date_range("2024-01-01", periods=config.days)
    ids = np.arange(config.sites)
    sites = pd.DataFrame(dict(site_id=ids, site_name=[f"Site {i + 1}" for i in ids], active=False))
    workers = pd.DataFrame(
        dict(
            worker_id=np.arange(config.workers),
            skill=np.resize(
                ["mason", "helper", "carpenter", "bar bender", "supervisor"], config.workers
            ),
            daily_wage=rng.integers(500, 950, config.workers),
            active=True,
        )
    )
    wages = pd.concat(
        [
            pd.DataFrame(
                dict(
                    worker_id=workers.worker_id,
                    rate=(workers.daily_wage * factor).round(),
                    effective_from=dates[t],
                )
            )
            for t, factor in [(0, 1), (240, 1.08), (480, 1.15)]
        ]
    )
    a = pd.MultiIndex.from_product(
        [dates, workers.worker_id], names=["date", "worker_id"]
    ).to_frame(index=False)
    a["site_id"] = rng.integers(config.sites, size=len(a))
    phase = ((a.date - dates[0]).dt.days - a.site_id * 35) / (config.days - 211)
    a["work_units"] = rng.choice([0.5, 1, 1.5], len(a), p=[0.1, 0.86, 0.04])
    demand = (
        (0.45 + 0.5 * np.sin(np.pi * phase))
        * np.where(a.date.dt.day_of_week == SUNDAY, 0.2, 1)
        * np.where(a.date.dt.month.between(6, 9), 0.7, 1)
        * np.where(a.date.dt.strftime("%m-%d").isin(["11-01", "10-20"]), 0.1, 1)
    )
    a = a[phase.between(0, 1) & (rng.random(len(a)) < demand)].copy()
    a["ref"] = "W" + a.index.astype(str)
    m = (
        a.sample(frac=0.3, random_state=config.seed)[["date", "site_id"]]
        .rename(columns={"date": "purchase_date"})
        .reset_index(drop=True)
    )
    m["invoice_ref"] = "M" + m.index.astype(str)
    m["vendor"] = rng.choice(["North", "East", "West"], len(m))
    m["category"] = rng.choice(
        [
            "Sand",
            "Cement",
            "cement bag",
            "Block",
            "Adhesive",
            "Joining mortar",
            "Metal",
            "Crush sand",
            "Tile",
            "tiles",
            "Paint",
            "paint ",
        ],
        len(m),
    )
    m["quantity"] = rng.integers(5, 50, len(m))
    m["unit"] = np.where(
        m.category.str.contains("Sand|sand"), rng.choice(["brass", "Brass"], len(m)), "unit"
    )
    m["rate"] = (
        (100 + m.category.str.len() * 25)
        * (1 + (m.purchase_date - dates[0]).dt.days / 5000)
        * np.where((m.vendor == "East") & (m.purchase_date.dt.month == AUGUST), 1.35, 1)
    )
    m["discount"] = rng.integers(0, 50, len(m))
    m["additional_charges"] = rng.integers(0, 100, len(m))
    truth = []
    n = int((len(a) + len(m)) * config.anomaly_rate / 4)
    for frame, key, col, label in [
        (a, "ref", "work_units", "wage spike"),
        (m, "invoice_ref", "rate", "price spike"),
        (m, "invoice_ref", "quantity", "quantity typo"),
    ]:
        idx = rng.choice(frame.index, n, replace=False)
        frame.loc[idx, col] *= 10
        truth.append(pd.DataFrame(dict(ref=frame.loc[idx, key], type=label)))
    dup = m.sample(n, random_state=config.seed).copy()
    dup["ref"] = dup.invoice_ref + "-copy"
    truth.append(pd.DataFrame(dict(ref=dup.ref, type="duplicate")))
    m = pd.concat([m.assign(ref=m.invoice_ref), dup], ignore_index=True)
    tables = dict(
        workers=workers,
        wage_history=wages,
        sites=sites,
        attendance=a,
        materials=m,
        ground_truth=pd.concat(truth, ignore_index=True),
    )
    return financials(tables, dates, rng)


def financials(
    t: dict[str, pd.DataFrame], dates: pd.DatetimeIndex, rng: np.random.Generator
) -> dict[str, pd.DataFrame]:
    a = pd.merge_asof(
        t["attendance"],
        t["wage_history"],
        by="worker_id",
        left_on="date",
        right_on="effective_from",
    )
    m = t["materials"]
    # Match the per-invoice rounding used when importing canonical records.
    materials = (m.quantity * m.rate - m.discount + m.additional_charges).round(2)
    cost = (a.work_units * a.rate).groupby(a.site_id).sum() + materials.groupby(m.site_id).sum()
    budget = (cost / np.resize([1.25, 1.18, 0.78, 1, 1, 1, 1], len(cost))).round(2)
    c = pd.DataFrame(
        dict(
            site_id=cost.index,
            contract_value=(budget * 1.3).round(2),
            budgeted_cost=budget,
            start_date=dates[cost.index * 35],
            planned_end=dates[cost.index * 35 + len(dates) - 211],
        )
    ).reset_index(drop=True)
    t["contracts"] = c
    p = c.merge(pd.DataFrame(dict(x=np.linspace(0, 1, 11))), how="cross")
    p["as_of"] = p.start_date + (p.planned_end - p.start_date) * p.x
    p["percent_complete"] = (100 * p.x**2 * (3 - 2 * p.x)).round(2)
    t["progress"] = p[["site_id", "as_of", "percent_complete"]]
    r = p[p.x > 0].copy()
    r["date"] = r.as_of + pd.to_timedelta(rng.integers(0, 14, len(r)), unit="D")
    r["amount"] = (r.contract_value * 0.1).round(2)
    t["receipts"] = r[["site_id", "date", "amount"]]
    return t
