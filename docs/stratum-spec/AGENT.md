# Agent working rules

Read this file at the start of every session.

## Operating rules
1. Build only the current phase. Do not start work from a later phase, and do not add features that are not in these files.
2. Before writing code, re-read the phase file and the sections of the spec it references.
3. If a spec file is silent, ambiguous or contradicts another, stop and ask. Do not guess. Never assume access to real data or external systems.
4. Never invent data, benchmarks, accuracy figures or business results. Any figure shown to a user is computed from data, or is a user-entered assumption labelled as such in the UI.
5. Keep the diff small and reviewable. One task, one commit, conventional commit messages (`feat(api): add pareto endpoint`).
6. After each task run the full check suite: `make check` (lint, type-check, tests for both apps). Do not move on while it fails.
7. When a phase's acceptance criteria all pass, stop and report. Do not roll into the next phase.

## Code must read as written by an experienced engineer
- Small, single-purpose functions. Target under 30 lines, one level of abstraction each. Extract a function when a block needs a comment to explain what it does.
- No dead code, no commented-out code, no TODO or placeholder stubs, no unused imports or dependencies, no debugging output.
- Comments explain why, never what. Docstrings only on public functions whose behaviour is not obvious from name and types.
- No defensive boilerplate: no blanket `try/except`, no redundant `None` checks on typed values, no re-validation of data already validated at the boundary.
- No speculative abstraction: no base classes with one subclass, no factories for one product, no config for values that never change.
- Use the standard library and installed dependencies first. Add a dependency only when it removes real code, and justify it in the commit body.
- Naming is domain language (`variance_bridge`, `forecast_horizon`), not generic (`process_data`, `helper`, `utils2`).
- No emojis in code, commits, docs or UI.

## Definition of done (any task)
- Behaviour covered by tests where logic exists (analytics: always).
- Types are complete: `mypy --strict` on the API, `tsc --noEmit` with `strict` on the web app.
- Formatting and lint clean: `ruff`, `eslint`, `prettier`.
- UI states exist: loading, empty, error, populated.
- No new warning in the console or test output.

## Never do
- Never call an LLM to produce a number, a chart value or a recommendation figure.
- Never present correlation as causation. Findings state what was measured and its limitation.
- Never silently fall back when data is missing; the engine reports what it needs and the UI explains it.
- Never commit secrets. Never use or commit real business or personal data, anonymised or not; all data is synthetic or public.
- Never use mock or lorem content in the shipped UI. Use the seeded demo dataset.
