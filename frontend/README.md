# Frontend · Next.js

The browser UI lives here. [Routes](src/app) compose [features](src/features) and [shared components](src/components). The [API client](src/lib/api-client.ts) calls the [FastAPI backend](../backend) through the same origin.

Follow the [root setup](../README.md#run-locally) for local development. Run `npm --prefix frontend run build` from the repository root to build this application.

## Vercel settings

| Setting          | Value                                                                            |
| ---------------- | -------------------------------------------------------------------------------- |
| Repository       | lakshya-makwana/stratum                                                          |
| Branch           | main                                                                             |
| Root directory   | frontend                                                                         |
| Framework        | Next.js                                                                          |
| Build command    | npm run build                                                                    |
| API_INTERNAL_URL | Public HTTPS origin of the FastAPI service, without a trailing slash or API path |

The rewrite is compiled at build time. Redeploy when the API origin changes. Database credentials and JWT_SECRET belong exclusively on the API host. Set its WEB_ORIGIN to the final frontend origin.

Check the deployed web domain at `/api/v1/health`, `/demo` and `/login`. The repository root builds the legacy Vite prototype and does not serve these routes.
