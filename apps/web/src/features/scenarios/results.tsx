import { DataTable } from "@/components/charts/table";
import { Tornado } from "@/components/charts/tornado";
import type { S } from "@/features/analysis/use-analysis";
import { money, percent, signed } from "@/lib/format";
const labels = {
  revenue: "Revenue",
  variable_cost: "Variable cost",
  fixed_cost: "Fixed cost",
  total_cost: "Total cost",
  profit: "Profit",
  margin: "Margin",
};
type Metric = keyof typeof labels;
type Result = S["ScenarioResult"];

export function metrics(result: Result) {
  return (Object.keys(labels) as Metric[]).filter(
    (k) =>
      result.baseline[k] !== null ||
      (k === "margin" && result.measure === "profit"),
  );
}
export function amount(
  result: Result,
  key: Metric,
  source: "baseline" | "scenario",
) {
  const value = result[source][key];
  return key === "margin" ? percent(value) : money(value, result.currency);
}
export function delta(result: Result, key: Metric) {
  const value = result.delta[key];
  if (value === null) return "—";
  const good = key.endsWith("cost") ? value < 0 : value > 0;
  return (
    <span className={value === 0 ? "muted" : good ? "gain" : "loss"}>
      {key === "margin"
        ? (value > 0 ? "+" : "") + value + " pp"
        : signed(value, result.currency)}
    </span>
  );
}
export function Results({
  result: r,
  synthetic,
}: {
  result: Result;
  synthetic: boolean;
}) {
  const key = r.measure;
  return (
    <>
      <section className="scenario-result">
        <header>
          <h2>Projected {labels[key].toLowerCase()}</h2>
          <small>
            {synthetic ? "Synthetic · " : ""}
            {r.horizon_days} days
          </small>
        </header>
        <div className="headline-result">
          <strong>{money(r.scenario[key], r.currency)}</strong>
          {delta(r, key)}
        </div>
        <DataTable
          title="Baseline versus scenario"
          headers={["Measure", "Baseline", "Scenario", "Change"]}
          rows={metrics(r).map((k) => [
            labels[k],
            amount(r, k, "baseline"),
            amount(r, k, "scenario"),
            delta(r, k),
          ])}
        />
        <details>
          <summary>How the projection works</summary>
          <p>
            Recorded totals are scaled to {r.horizon_days} days using the
            inclusive baseline period. Volume changes variable costs and
            revenue. Price changes revenue independently. Fixed costs change
            only with category adjustments and the fixed amount. Margin changes
            use percentage points. These projections assume a constant daily
            rate and no price elasticity.
          </p>
        </details>
      </section>
      <Tornado result={r} />
    </>
  );
}
export { labels };
