# Phase 1 Data Centre

Follow the [foundation setup](foundation-status.md), run `make migrate` and start both services with `make dev`. Sign in at http://localhost:3000/datasets.

Choose a UTF-8 CSV or the first worksheet of an XLSX file up to 20 MB. Confirm the date and amount columns, optional fields and date order. Amounts are in INR. Review file row numbers before importing. Rejected rows are excluded, while warnings such as suspected duplicates stay in the dataset. Similar names are suggestions only. Open a dataset to see its checks, capabilities and cost categories. Category changes save immediately.

Choose **Generate synthetic data** to create a separate dataset in your workspace. The default seed is 42. Seasonality, overruns and anomalies are deliberately planted. The generator models 50 workers and seven sites. The resulting figures describe generated records only.

## Demo data

Run `make seed` to create separate synthetic and public workspaces. The command exports source CSVs and ground_truth.csv under apps/api/.data/synthetic. The ignored .data directory also caches the public workbook. The public sample uses positive quantities and prices from the first 5,000 rows of UCI Online Retail by Daqing Chen (2015), DOI 10.24432/C5BW33, CC BY 4.0. Amounts are GBP, with no costs or currency conversion. Demo workspaces are reserved for the later read-only demo route.

Local verification on 21 December 2026 used PostgreSQL 17. Two seed runs left one dataset per demo workspace, with 20,689 synthetic rows and 4,918 public rows. The production web build and make check passed. The suite included 14 API tests with 96% statement coverage and four web unit tests. Three Chromium tests covered authentication, tablet validation, import, persistence and synthetic generation. Remote CI remains unverified.
