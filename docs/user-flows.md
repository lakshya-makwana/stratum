# User experience and flows

## Navigation

Workspace → Data → Overview → Forecast → Decisions → Report. Keep active dataset, analysis period, currency, and synthetic-data status visible. A new dataset version never silently changes a saved scenario or report.

## First use

Choose a synthetic demo or upload a CSV bundle. Explain required files and show sample headers. Display row-level validation errors with a downloadable error list. Preview coverage and totals before publication. When a module lacks inputs, explain which inputs are missing and let the user continue with supported analyses.

## Overview

Show revenue, gross profit, contribution, and operating profit with definitions, period comparisons, coverage, and evidence links. Use a reconciled profit bridge and category/product drilldowns. Distinguish observations from hypotheses; a high cost concentration is not proof of waste.

## Forecast

Select supported SKUs and a four-week horizon. Show actual history, predicted demand, chosen method, baseline comparison, and holdout errors. Flag short histories, gaps, stockouts, and unsupported series. Avoid confidence language without measured interval coverage.

## Decisions

Scenario tab: expose price, volume, cost, fixed-expense, recurring-cost, and investment assumptions with units and bounds. Show baseline and scenario side by side, with operating impact separate from investment cash outlay. Reset restores baseline assumptions. Saving creates an immutable run.

Optimization tab (stretch module, built after the core release): show inventory date, demand source, budget, capacity, unit costs, and holding-cost assumptions before execution. Output recommended quantities, objective comparison, budget/capacity usage, and unfilled demand. Infeasible and timeout results have clear explanations; never show an unverified allocation as optimal.

## Report

Select compatible runs from the same dataset. Review executive diagnosis, evidence-backed recommendations, modeled impact, limitations, and implementation roadmap. Export PDF with calculation appendix and synthetic/projected labels. Optional AI narration (deferred) can fail without preventing deterministic export.

## Interaction requirements

Use accessible tables alongside charts; provide descriptive labels, units, keyboard controls, visible focus, and errors connected to inputs. Do not rely only on colors. Preserve inputs after a failed submission, prevent duplicate requests, show a progress state for requests that take more than a moment, and announce completion or failure. Every chart has an empty state and a route back to data-quality details.
