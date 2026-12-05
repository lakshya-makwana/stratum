# Phase 5 — Optimisation and Risk (about 1.5 weeks)

## Goal
Two genuine optimisation problems with measured improvement over a baseline, and a Monte Carlo risk module.

## Tasks
1. `analytics/optimization.py`: budget allocation LP with piecewise response segments, workforce allocation transportation LP, both with baseline comparison per `04-ANALYTICS.md`.
2. Tests: tiny problems with known optima, infeasible-input handling (clear error), "objective never worse than baseline" property.
3. `analytics/risk.py`: day-bootstrap Monte Carlo with seed, percentiles, exceedance and loss probabilities, histogram bins.
4. Tests: constant history gives a point mass; same seed gives identical output; exceedance probability on a two-value fixture matches the exact answer.
5. Endpoints: `/optimize/budget`, `/optimize/workforce`, `/risk/monte-carlo`.
6. Web: optimisation page with two tabs (assumption forms, plan versus baseline table and chart, assumption tags), risk page (controls, histogram with budget marker, probability readouts, sample-size warning).
7. Extend `scripts/benchmark_forecast.py` or add `scripts/benchmark_optimization.py` to record optimiser improvement over baseline and Monte Carlo runtime into `docs/results/`.

## Acceptance criteria
- Optimiser results are feasible (constraints verified in tests) and never worse than baseline.
- Monte Carlo of 10,000 runs completes in under 2 seconds on the demo data.
- Every assumption-driven input is visibly tagged; infeasible inputs return a readable validation error.
- `make check` passes.

## Out of scope
Integer-heavy routing problems, nonlinear solvers, correlation modelling beyond day-bootstrap.
