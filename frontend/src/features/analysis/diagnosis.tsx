import { ParetoChart } from "@/components/charts/pareto";
import { Waterfall } from "@/components/charts/waterfall";
import { DataTable } from "@/components/charts/table";
import { dateLabel, money, percent } from "@/lib/format";
import { useAnalysis, type S } from "./use-analysis";
import { Failure, Loading, Missing } from "./states";

function Findings({
  items,
  currency,
}: {
  items: S["Finding"][];
  currency: string;
}) {
  if (!items.length) return null;
  return (
    <section className="findings">
      <h2>Findings</h2>
      {items.map((i) => (
        <details key={i.label}>
          <summary>{i.label}</summary>
          <p>
            {Object.entries(i.evidence)
              .map(
                ([key, value]) =>
                  key +
                  " " +
                  (key === "share"
                    ? percent(value * 100)
                    : money(value, currency)),
              )
              .join(" · ")}
          </p>
          <p>
            <strong>Method</strong> {i.method}
          </p>
          <p>
            <strong>Limitation</strong> {i.limitation}
          </p>
        </details>
      ))}
    </section>
  );
}

function CostControl({
  dataset,
  asOf,
}: {
  dataset: S["Detail"];
  asOf: string;
}) {
  const enabled = !!dataset.capabilities.has_plans;
  const query = useAnalysis(
    dataset.id,
    "cost-control",
    { as_of: asOf },
    enabled,
  );
  if (!enabled)
    return (
      <Missing>
        Cost control needs project budgets and progress snapshots. Generate
        synthetic site operations to explore it.
      </Missing>
    );
  if (query.error) return <Failure error={query.error} retry={query.refetch} />;
  const data = query.data;
  if (!data) return <Loading />;
  if (!data.sites.length)
    return (
      <p>No projects had started by this date. Choose a later end date.</p>
    );
  const fmt = (v: number | null) => money(v, data.currency);
  const sales = !!dataset.capabilities.has_revenue;
  return (
    <>
      <p>
        Through {dateLabel(data.as_of)} ·{" "}
        {data.sites.filter((s) => s.status === "overrun").length} of{" "}
        {data.sites.length} projects are projected to exceed budget by more than{" "}
        {percent(data.tolerance * 100)}.
      </p>
      <DataTable
        title="Project cost control"
        headers={[
          "Entity",
          "Status",
          "Progress",
          "CPI",
          "Budget",
          "Actual",
          "EAC",
          "VAC",
          "Earned value",
          "Snapshot",
          ...(sales ? ["Receipts", "Contract", "Projected margin"] : []),
        ]}
        rows={data.sites.map((s) => [
          s.entity,
          <span key="status" className={"status " + s.status}>
            {s.status.replace("_", " ")}
          </span>,
          percent(s.percent_complete),
          s.cpi?.toFixed(2) ?? "—",
          fmt(s.budget),
          fmt(s.actual),
          fmt(s.eac),
          fmt(s.vac),
          fmt(s.ev),
          s.snapshot ? dateLabel(s.snapshot) : "—",
          ...(sales
            ? [fmt(s.receipts), fmt(s.contract), percent(s.projected_margin)]
            : []),
        ])}
      />
      <details>
        <summary>How projections work</summary>
        <p>
          Earned value is budget multiplied by estimated completion. The cost
          performance index (CPI) divides earned value by actual cost. Estimated
          cost at completion (EAC) is budget divided by CPI. Variance at
          completion (VAC) is budget minus EAC.
        </p>
        <p>
          {data.limitation} A projection needs positive actual costs and
          progress. Smaller projected overruns are marked at risk.
        </p>
      </details>
    </>
  );
}

export function Diagnosis({
  dataset,
  selection,
  earlier,
}: {
  dataset: S["Detail"];
  selection: { start: string; end: string; kind: string; by: string };
  earlier: { start_a: string; end_a: string };
}) {
  const ranked = useAnalysis(dataset.id, "diagnosis/pareto", selection);
  const separate =
    earlier.start_a !== selection.start || earlier.end_a !== selection.end;
  const variance = useAnalysis(
    dataset.id,
    "diagnosis/variance",
    { ...selection, ...earlier },
    separate,
  );
  const label = selection.kind === "cost" ? "Cost" : "Revenue";
  const result = variance.data;
  return (
    <>
      {ranked.error ? (
        <Failure error={ranked.error} retry={ranked.refetch} />
      ) : !ranked.data ? (
        <Loading />
      ) : (
        <>
          <Findings
            currency={ranked.data.currency}
            items={[...ranked.data.findings, ...(result?.findings ?? [])]}
          />
          {ranked.data.items.length ? (
            <ParetoChart data={ranked.data} measure={label} />
          ) : (
            <p className="notice">
              No {selection.kind} records in period B. Choose different dates.
            </p>
          )}
        </>
      )}
      {!separate ? (
        <p className="notice">
          Choose two different periods to compare changes.
        </p>
      ) : variance.error ? (
        <Failure error={variance.error} retry={variance.refetch} />
      ) : !result ? (
        <Loading />
      ) : (
        <>
          {earlier.end_a >= selection.start &&
            earlier.start_a <= selection.end && (
              <p className="notice">
                The periods overlap. Both totals include the shared dates.
              </p>
            )}
          {result.movement.items.length ? (
            <Waterfall
              title={label + " change by " + selection.by}
              bridge={result.movement}
              currency={result.currency}
            />
          ) : (
            <p>No matching records in either period. Change the filters.</p>
          )}
          {result.profit ? (
            <Waterfall
              title="Profit change"
              bridge={result.profit}
              currency={result.currency}
            />
          ) : (
            <Missing>
              Add {dataset.capabilities.has_revenue ? "cost" : "revenue"}{" "}
              records to compare profit.
            </Missing>
          )}
        </>
      )}
      <section className="control">
        <h2>Project cost control</h2>
        <CostControl dataset={dataset} asOf={selection.end} />
      </section>
    </>
  );
}
