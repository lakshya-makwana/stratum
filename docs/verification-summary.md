# Website verification — 28 November 2026

## Calculation and import checks

20 Vitest checks cover hand-calculated financials, zero-change and investment separation, scenario arithmetic and bounds, profit bridge reconciliation, comparable-period gates, malformed/duplicate/invalid CSV rows, complete/partial imports, byte/row bounds, files above the former 5 MB cap, temporal baseline evaluation, missing-history handling, and report evidence labels.

## Browser workflow checks

Reviewed at 1440x1000 and 390x844. Exercised scenario controls, report parity and Markdown download, insufficient forecast history, mobile navigation, dialog focus wrap and Escape, invalid-date feedback, validated preview, partial-expense safeguards, demo restoration, larger-file validation, cancellation and the 50 MB boundary. No browser runtime errors were observed. See verification/evidence.json and its rendered observation records.

A 7,068,964-byte CSV containing 40,000 sales rows validated with expected revenue ₹40,00,000 and COGS ₹24,00,000. A 52,428,801-byte file was rejected. A 49,188,964-byte file rendered validation progress and the dialog was cancelled without replacing the active dataset. These are functional observations, not performance benchmarks or guarantees for every 50 MB file.

## Build

TypeScript validation and Vite production bundling pass. Vite emits non-blocking notices for the upstream lucide-react use-client directives in this client-only application.

## Limits

The full v2 core release is not complete. No backend isolation, RLS, saved-run persistence, cloud deployment, backup restoration, spec-aligned weekly candidate model, or server-generated PDF has been tested because those components are not implemented. Print/save-as-PDF uses the browser print dialog and has a print stylesheet; completed PDF output has not been independently inspected. Accessibility checks are focused smoke checks, not a certification.
