# Security and data handling

## Data classification

Use synthetic or appropriately licensed public data for the default demo. Real business data requires permission, minimization, and removal of customer/employee identifiers before upload. The optional contracting-business idea is not authorization to access family business data or integrate Attendly.

## Access controls

Authenticate public deployments. Resolve workspace membership on every request, including exports and deletion. Use role checks for mutation and a least-privilege database account. Enable database row-level security on all workspace tables as a required control, and keep application checks as well. Never trust client-supplied workspace IDs as proof of access.

## Upload and storage controls

Accept only documented CSV formats, enforce byte/row/time limits, sanitize filenames, parse as data, and store objects privately under server-generated keys. Use expiring authorized download links. Neutralize spreadsheet-formula cells in exported CSVs where text begins with =, +, -, or @ without corrupting numeric types. Avoid logging raw rows or signed URLs.

## Secrets and provider boundaries

Keep credentials in environment/secret storage and out of Git, browser bundles, and reports. Use TLS. Before enabling external AI (deferred), decide provider retention settings and permitted fields. Send only minimized aggregate evidence; no raw personal data. If AI is added later, treat imported text as untrusted data, never as report-generation instructions. Validate AI claims against evidence and fall back to deterministic text.

## Retention and deletion

Proposed default for the portfolio deployment: retain synthetic demo data; delete abandoned real-data uploads after 7 days and retained real datasets/reports after 30 days unless the owner explicitly chooses another documented policy. Make the active policy visible before upload. Define deletion propagation through database records, artifacts, caches, and backups; disclose backup expiry separately rather than promise immediate physical erasure. Implement and test these policies before accepting real data.

## Operations

Redact logs, rotate leaked secrets, restrict administrative access, and audit dataset publication, report generation, membership changes, and deletion. Do not expose an unauthenticated upload service to the public. Threat review must cover cross-workspace access, malicious/oversized CSVs, injection, data leakage through exports, provider output fabrication, and cost exhaustion.
