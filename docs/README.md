# Stratum documentation

The December 2026 [Stratum specification](stratum-spec/README.md) supersedes the retail planning documents below for the new `apps/api` and `apps/web` implementation. See [foundation status](foundation-status.md). The documents below are retained as historical context for the existing root React/Vite prototype.

Business Strategy & Decision Intelligence — turning business data into measurable strategic decisions.

Status: planning, not implemented. Prepared 28 November 2026. Revision 2: scope trimmed for a solo build.

## What changed in revision 2

- Core product: business diagnosis (reconciled profit bridge), scenario engine, and executive report. Forecasting stays deliberately simple. Inventory optimization is a stretch module built only after the core is released.
- No job queue or worker. Imports, runs, and reports execute inside the API request with explicit time budgets.
- Authentication, PostgreSQL, and private file storage come from a managed backend (Supabase proposed) instead of being built.
- Power BI, Excel, and AI narration are deferred until the core release gate passes.
- Phases are reorganized around a "core complete" gate. Data work gets two weeks. A real small-business engagement, with permission and anonymization, is the preferred data source; synthetic data is the fallback.
- Schedule is six to seven weeks, still an estimate and not a commitment.

## Reading order

1. [Idea](idea.md): problem, audience, and value proposition.
2. [Requirements](requirements.md): MVP boundaries and acceptance criteria.
3. [Phases](phases.md): milestones, dependencies, and completion gates.
4. [Plan](plan.md): actionable implementation backlog.
5. [Architecture](architecture.md): components, responsibilities, and proposed stack.
6. [Data model](data-model.md): ingestion contracts and persistent entities.
7. [Analytics methodology](analytics-methodology.md): financial definitions and model evaluation.
8. [API specification](api-spec.md): proposed backend contract.
9. [User experience](user-flows.md): screens and critical interactions.
10. [Testing](testing.md): correctness and release evidence.
11. [Security](security.md): data handling and access controls.
12. [Deployment](deployment.md): environments, operations, and release checklist.
13. [Consulting case study](case-study.md): demonstration and portfolio deliverables.
14. [Risks and decisions](risks-and-decisions.md): assumptions, risks, and unresolved choices.
15. [Source](source.md): provenance and scope interpretation.

## Documentation rules

The shared conversation supplies the concept; detailed schemas, contracts, milestones, and thresholds are proposed design decisions. No implementation, business outcome, model accuracy, or customer validation is claimed. Checklists start unchecked. Record changes to scope in risks-and-decisions.md and update affected documents together.

The default domain is a single retail business. A contracting-business adaptation is a later option requiring a separate domain contract. The schedule is an estimate for a focused solo portfolio build, not a delivery commitment.
