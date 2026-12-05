# Idea: Stratum

## Problem

An SME can grow sales while losing profitability because of product mix, purchasing costs, discounts, overhead, and excess inventory. Spreadsheets and isolated dashboards expose numbers but often leave managers to connect causes, evaluate tradeoffs, and decide what to do.

## Product

Stratum turns uploaded sales, expenses, product costs, and inventory data into an evidence-backed diagnosis, a simple demand outlook, and a tested action plan. A manager should be able to answer: What changed? What is driving it? What can we do? What assumptions and risks affect the result?

## Audience and career objective

Primary product user: owner or operations manager of a small retail business. Secondary user: analyst preparing a management recommendation. Portfolio audience: recruiters and interviewers evaluating consulting, business analysis, technology consulting, data analysis, and operations skills. This project supports a career narrative; it does not guarantee employment.

## Modules

Core (must ship):

1. Business health: revenue and contribution trends, expense breakdowns, product profitability, and a reconciled profit bridge.
2. Decision scenarios: explicit what-if assumptions with baseline versus scenario comparison.
3. Consulting report: an executive recommendation that links the evidence, scenario, and limitations.

Supporting (kept simple):

4. Demand outlook: weekly forecast for categories or top SKUs, a visible baseline, one candidate model, and honest backtesting.

Stretch (only after the core is released):

5. Inventory allocation: single-period purchase optimization under budget and storage constraints.

Optional generative AI may later narrate verified results; it must not calculate business facts.

## Why this scope

The consulting value sits in diagnosis, assumptions, tradeoffs, and recommendation. Heavy infrastructure (queues, workers, custom auth) adds engineering polish but little consulting evidence, so it is replaced with managed services and synchronous processing. Engineering depth still shows through typed imports, SQL aggregation, temporal validation, tested financial arithmetic, and access control.

## Example engagement

A retailer reports growing revenue and shrinking operating profit. Stratum identifies changes in margins and expense categories, shows a demand outlook for key products, and compares a scenario with a baseline. The report separates modeled savings, implementation costs, and uncertainty. If the data is synthetic, all figures are labeled synthetic. All projected improvements remain projections.

## Data source preference

Preferred: one real small business (a family shop or a known owner) that gives permission, with identifiers removed. This produces a real recommendation and owner reaction, which is stronger evidence than a polished synthetic demo. Fallback: a documented synthetic generator or a licensed public dataset. Decide by the end of week 2.

## Engineering and consulting depth

| Discipline | Demonstration |
| --- | --- |
| DBMS and data engineering | Typed imports, SQL aggregation, dataset versions, lineage |
| Statistics and ML | Temporal validation, forecast errors, baseline comparison |
| Operations research (stretch) | Objective function, constraints, feasibility, baseline comparison |
| Software engineering | API contracts, modular services, meaningful tests, deployment |
| Consulting | Issue tree, Pareto analysis, unit economics, recommendation roadmap |
| Communication | Executive narrative with auditable evidence |

## Boundaries

Begin with retail, one currency per workspace, CSV ingestion, and weekly demand. Exclude real-time ERP integrations, autonomous purchasing, multi-currency accounting, causal claims from correlations, custom queues and workers, and enterprise-scale customization. Customer segmentation, supplier intelligence, anomaly detection, Monte Carlo simulation, Power BI and Excel companions, AI narration, and a contracting domain are expansion candidates after the core release.

## Success

A reviewer can upload a supported dataset, reconcile KPIs, inspect a forecast against a baseline, change scenario assumptions, and export a traceable recommendation in a short demonstration. With the stretch module, they can also see a constrained purchase allocation compared with a baseline.
