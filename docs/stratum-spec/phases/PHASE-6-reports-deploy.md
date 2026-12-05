# Phase 6 — Reports, Deployment and Case Study (about 1 week)

## Goal
A deployed product with exports, a demo workspace and the evidence package for the resume.

## Tasks
1. `reports/pdf.py` and `reports/excel.py` per `04-ANALYTICS.md`; endpoints `/report.pdf` and `/report.xlsx`. Reports reuse service outputs, no recomputation logic in the report layer.
2. Web reports page: section selection, preview, download.
3. Demo workspace route (`/demo`) read-only, no auth, seeded data, persistent banner stating what is synthetic and what is public.
4. Deployment: Dockerfiles, production config, migrations on release, web on Vercel, API on Render or Fly, Postgres on Neon. Environment variables documented in the README.
5. Playwright smoke test covering the demo flow: overview, diagnosis, forecast, scenario, risk, report download.
6. Documentation: root `README.md` with architecture diagram, screenshots, run instructions, limitations; `docs/case-study.md` (problem, data, method, results table from `docs/results/`, limitations, next steps).
7. Final consistency pass: remove unused code and dependencies, confirm no real or personal data exists anywhere in the repository or history, confirm every figure in the README and case study traces to a results file and is labelled synthetic or public.

## Acceptance criteria
- Deployed URL works for the demo without login; authenticated flow works end to end.
- PDF and Excel contain only engine-produced numbers and the limitations section.
- Lighthouse accessibility at least 95 on the main pages; CI green; smoke test green.
- Resume bullets can each cite a number from `docs/results/`.

## Resume evidence checklist
Forecast MAE and MASE versus naive on public data, anomaly precision and recall on injected ground truth (labelled synthetic), overrun detection on planted overruns (labelled synthetic), optimiser improvement versus baseline on synthetic inputs, Monte Carlo runtime, test coverage, dataset sizes. Resume wording must say the operational data is synthetic and modelled on a contractor operations schema; it must not imply real client data or real savings.
