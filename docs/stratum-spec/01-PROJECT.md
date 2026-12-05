# Project definition

## One-line pitch
Understand the business. Simulate decisions. Optimise outcomes.

## Problem
Dashboards show what happened. Small businesses and analysts also need to know why costs moved, which projects are overrunning, what is abnormal, what is likely next, and which decision is financially best and how risky it is. Stratum answers those with transparent, reproducible calculations.

## Product
A web application with a workspace per user. A user creates a dataset (file upload, the synthetic site-operations dataset, or a public dataset), maps it to the canonical schema, and gets these modules:

| Module | Question answered |
| --- | --- |
| Data Centre | Is my data usable? What is wrong with it? |
| Overview | How are costs, revenue and profit trending? |
| Diagnosis | Where does the money go, what changed, which projects are overrunning? |
| Forecast | What is likely over the next weeks, and how uncertain is it? |
| Anomalies | Which records are unusual, and why? |
| Scenario Lab | What happens if prices, volumes or costs change? |
| Optimisation | What is the best allocation under constraints? |
| Risk | What is the probability of exceeding a budget or making a loss? |
| Reports | Can I export findings as PDF or Excel? |

## Universality
All engines operate on one canonical schema (`03-DATA.md`), never on source-specific tables. Adding a source means writing an adapter or mapping, not touching engines. Engines declare the data they require; when it is missing (for example no revenue or no project plans) they are disabled with a clear explanation, not faked.

## Data policy
No real business data appears anywhere in the repository, database, demo or documentation. The owner's family business data is private and is not used, even anonymised. Stratum does not connect to any production system.

Evidence comes from:
- A synthetic site-operations dataset produced by a deterministic generator whose schema mirrors a real operations system (workers, wage history, sites, attendance, materials, contracts, receipts). Because it is generated, its ground truth is known and tests can verify that engines recover it.
- Public datasets for forecasting and revenue-side validation (`03-DATA.md`).

## Honesty rules (these shape UI copy, the case study and the resume)
- Every screen that shows synthetic data says so. The demo carries a persistent banner.
- Results on synthetic data demonstrate that the engines recover known structure and behave correctly. They are not evidence of real-world business impact, and no document may claim savings, profit improvements or accuracy "for a client".
- Seasonality, overruns and anomalies in the synthetic data exist because the generator put them there. Say so wherever results are reported.
- Real-world forecasting performance is measured on public data only (M5 and similar).
- Forecast accuracy is always reported against baselines, even when the result is "no better than naive".
- Optimisation inputs not derived from data (channel responses, site requirements) are labelled as assumptions.
- Public retail datasets lack cost data; any margin demo on them uses a cost layer labelled synthetic.

## Non-goals (v1)
AI chat assistant, market intelligence, NPV/IRR appraisal, multi-user collaboration, billing, mobile app, real-time streaming, multi-currency, any integration with a live production system.

## Deliverables
Deployed app with demo workspace, GitHub repository, a 3-minute demo video, a short case-study document, and a results table (forecast error vs baseline on public data, anomaly precision and recall on injected ground truth, optimiser improvement vs baseline, runtime), each labelled with its data source.
