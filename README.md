# Stratum

The current build follows the [December specification](docs/stratum-spec/README.md) in `apps/api` (FastAPI) and `apps/web` (Next.js). See [setup and verification](docs/foundation-status.md) for the new stack. The content below describes the preserved root React/Vite prototype.

Run the new app with `make dev`, after following the linked database and dependency setup. Open http://localhost:3000/register. The Data Centre imports CSV and XLSX files and generates synthetic site records. See the [Phase 1 guide](docs/data-centre.md).

Open a dataset and choose **Overview** or **Diagnosis** to explore trends, compare periods and review project budgets. The [Phase 2 guide](docs/overview-diagnosis.md) explains the calculations and data requirements.

Choose **Forecast** to compare models against a last-value baseline or **Anomalies** to inspect unusual records. The [Phase 3 guide](docs/forecast-anomalies.md) covers validation, limitations and reproducible benchmarks.

Choose **Scenario Lab** to adjust prices, volumes and costs, then save and compare projections. The [Phase 4 guide](docs/scenario-lab.md) explains the baseline, sensitivity chart and saved results.

## Preserved website prototype

Business Strategy & Decision Intelligence for retail SMEs. Understand profit movement, test business assumptions, and turn the evidence into a decision brief.

## Website first

The first working website is built with React, TypeScript, and Vite. It currently runs entirely in the browser. The [revision 2 planning documents](docs/README.md) are the current product specification; [implementation status](docs/implementation-status.md) distinguishes working features from the full release requirements.

### Run locally

Use Node.js 22.12+ (developed with Node 26) and npm.

```bash
npm ci
npm run dev
```

Open http://127.0.0.1:5173. To verify and produce a static build:

```bash
npm test
npm run build
npm run preview
```

## Working features

- Responsive business overview with synthetic retail data, year selection, revenue chart, category margins, and reconciled operating-profit bridge.
- Transparent scenario assumptions and baseline comparison, separating investment cash outflow from operating profit.
- Demand baseline exploration with visible historical validation and unsupported-history states.
- CSV ledger validation, preview, and explicit expense-completeness gating.
- Executive decision brief with Markdown evidence export and browser print/save-as-PDF styling.
- Self-hosted fonts; no external AI calls or data-upload service.

Uploads and scenario inputs are held in memory and reset on reload. All demo data is synthetic. Forecasts and scenario effects are projections. This is not the completed core release: accounts, managed persistence, workspace isolation, versioned saved runs, and server-generated reports remain to be built.

## Direction from revision 2

Core: diagnosis, scenarios, and report; supporting demand outlook; inventory allocation only after core release. The planned API is synchronous FastAPI with request deadlines. Supabase is the proposed managed auth/PostgreSQL/private-storage provider. No queue or worker is planned. AI narration, Power BI, and Excel are deferred.

## Source layout

- `src/domain.ts`: financial, scenario, and forecast calculations.
- `src/demo.ts`: deterministic synthetic retail fixture.
- `src/csv.ts`: bounded CSV parser, validator, and sample export.
- `src/report.ts`: deterministic report and evidence notes.
- `src/main.tsx`, `src/styles.css`: website and responsive visual system.
- `tests/`: financial, import, temporal, and export verification.
- `docs/`: current v2 specification plus implementation records.

No production service or cloud account is configured by this repository. Do not upload personal data or treat modeled effects as realized business savings.
