# Stratum

**[Frontend · Next.js](frontend)** · **[Backend · FastAPI](backend)** · [Database migrations](backend/migrations) · [Release checklist](backend/README.md#publication-checklist)

This monorepo keeps the two deployable applications in top-level directories. The root `src/` and `public/` directories belong to the earlier Vite prototype. Use `frontend` as the Vercel root and `backend` as the Render root.

Stratum helps a contractor or analyst trace changes in costs, compare forecasts with a simple baseline and test decisions before committing money or staff.

[Open the local demo](http://localhost:3000/demo) after setup. The demo separates synthetic contractor operations from public retail transactions. You can explore both without signing in. Register a private workspace to upload CSV or Excel data and save scenarios.

![Synthetic site operations overview](docs/screenshots/demo-overview-light.png)

## Architecture

```mermaid
flowchart LR
  Browser --> Web[Next.js on Vercel]
  Web -->|same-origin API proxy| API[FastAPI on Render]
  API -->|workspace-scoped queries| DB[(PostgreSQL on Neon)]
  API --> Engine[Analytics and optimization]
  Engine --> Reports[PDF and Excel]
  Reports --> API
```

The diagram shows the intended production topology. The original Vite application remains available as a [separate prototype](docs/prototype-readme.md).

## Run locally

Install Node.js 24, npm, Python 3.12, uv, Make and Docker Compose. An existing PostgreSQL server also works. Run these commands from the repository root.

```sh
cp .env.example .env
openssl rand -hex 32
# Use the generated value for JWT_SECRET in .env before starting the API.
docker compose up -d --wait db
make install
make migrate
make seed
make dev
```

The web app uses [localhost:3000](http://localhost:3000/login). The [API health check](http://127.0.0.1:8000/api/v1/health) includes a database query. Seeding imports public UCI Online Retail on the first run. For offline synthetic data only, run `cd backend && .venv/bin/python -m scripts.seed --synthetic-only` in a subshell instead of `make seed`.

## Explore a decision

1. Import data in the [Data Centre](docs/data-centre.md) and review rejected rows and quality checks.
2. Use [Overview and Diagnosis](docs/overview-diagnosis.md) to inspect category concentration, changing costs and project overruns.
3. Compare [forecast validation and anomaly flags](docs/forecast-anomalies.md). The retail sample is too short for forecast validation. Use the synthetic workspace for the interactive forecast.
4. Change assumed price, volume or cost in [Scenario Lab](docs/scenario-lab.md). Compare budget allocations against a bounded equal split or workforce costs against historical staffing.
5. Run Risk to resample observed days. Reports lets you preview sections and download a PDF or a workbook with scenario formulas. Risk in the report uses the displayed default settings, independently of the last interactive run.

![Report selection and preview](docs/screenshots/demo-reports-light.png)

## Configuration and release

| Variable | Set on | Purpose |
| --- | --- | --- |
| APP_ENV | API | development locally, production in the API container |
| DATABASE_URL | API | Pooled Neon URL for app traffic. The API selects psycopg and retains TLS parameters |
| DATABASE_URL_UNPOOLED | API | Direct Neon URL for Alembic. Local PostgreSQL can use DATABASE_URL for both |
| TEST_DATABASE_URL | Tests | Isolated PostgreSQL database for the API test suite |
| JWT_SECRET | API | Private random signing secret of at least 32 characters |
| WEB_ORIGIN | API | Exact browser origin, including scheme, without a trailing slash |
| COOKIE_SECURE | API | true over HTTPS, false only for local HTTP |
| API_INTERNAL_URL | Web build | API origin without a trailing slash. Defaults to http://127.0.0.1:8000 |
| PORT | API container | HTTP port provided by the host |

The root Neon policy declares Postgres only. With the CLI linked to the desired project and branch, run `neon deploy` from the repository root. Confirm the selected branch before running `make migrate` and `make seed`. The API reads the root .env and then .env.local, with process variables taking priority. Keep both files private. The CLI's branch metadata and function host suffix are informational. The browser accesses only the FastAPI endpoints.

Use a dedicated Neon database. Link the repository to Render using [the blueprint](render.yaml) and set both database URLs and the intended Vercel origin. The API container runs Alembic before accepting requests. Seed new demo databases separately. Release one API instance at a time. In Vercel select `frontend` as the project root and set API_INTERNAL_URL before building. Redeploy after changing that URL. Keep database credentials and signing keys off the web service. Verify health, anonymous exports, registration, login and logout on the final HTTPS origin.

## Verification and limitations

Run `make check` and `make build`. Use a migrated test database for checks and a disposable application environment for the full browser suite, which registers accounts. To test only the read-only demo, use `npm --prefix frontend run test:smoke -- --grep "read-only demo"`. With both development servers running, run `cd frontend && npx playwright install chromium && npm run test:smoke`. For the prototype, run `npm ci && npm test && npm run build` at the root.

[Case study and measured results](docs/case-study.md) · [Specification](docs/stratum-spec/README.md)

Forecast errors depend on the selected history. Anomalies require review. Optimization ignores travel and scheduling constraints, and assumes user-supplied response rates. Workforce allocation needs skill and wage metadata from the site adapter. The bootstrap preserves same-day relationships but omits time dependence. Modeled savings have not been realized or independently validated.
