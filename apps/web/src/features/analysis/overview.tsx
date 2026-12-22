import { Trend } from "@/components/charts/trend";
import { money, dateLabel, percent, signed } from "@/lib/format";
import { useAnalysis, type S } from "./use-analysis";
import { Missing, Loading, Failure } from "./states";
function Kpis({ data }: { data: S["Overview"] }) {
  const {
    currency,
    totals: { current, change, previous_period: prior },
  } = data;
  return (
    <>
      <dl className="metrics">
        {(["cost", "revenue", "profit", "margin"] as const).map((k) => {
          const value = current[k],
            delta = change?.[k];
          return (
            <div key={k}>
              <dt>{k}</dt>
              <dd
                title={k === "margin" ? percent(value) : money(value, currency)}
              >
                {k === "margin" ? percent(value) : money(value, currency, true)}
              </dd>
              <small>
                {delta == null
                  ? value == null
                    ? "Unavailable"
                    : ""
                  : k === "margin"
                    ? (delta > 0 ? "+" : "") + delta + " pp"
                    : signed(delta, currency, true)}
              </small>
            </div>
          );
        })}
      </dl>
      <p className="context">
        {prior
          ? "Changes versus " +
            dateLabel(prior.start) +
            " – " +
            dateLabel(prior.end) +
            ". Margin changes are in percentage points."
          : "Select a shorter period to compare with an equal number of earlier days."}
      </p>
      {current.revenue === null || current.cost === null ? (
        <Missing>
          Add {current.cost === null ? "cost" : "revenue"} records to calculate
          profit and margin.
        </Missing>
      ) : current.revenue === 0 ? (
        <p>Margin requires nonzero revenue for this period.</p>
      ) : null}
    </>
  );
}
function Breakdown({
  items,
  title,
  currency,
}: {
  items: S["Item"][];
  title: string;
  currency: string;
}) {
  const total = items.reduce((sum, i) => sum + i.amount, 0);
  return (
    <section className="breakdown">
      <h2>{title}</h2>
      {items.length === 0 ? (
        <p>No matching records. Change the period or measure.</p>
      ) : (
        <ol>
          {items.map((i) => (
            <li key={i.label}>
              <div>
                <span>{i.label}</span>
                <strong>{money(i.amount, currency)}</strong>
                <span>{percent((100 * i.amount) / total)}</span>
              </div>
              <div className="track">
                <div style={{ width: (100 * i.amount) / total + "%" }} />
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
export function Overview({
  id,
  selection,
}: {
  id: string;
  selection: Record<string, string>;
}) {
  const query = useAnalysis(id, "overview", selection);
  if (query.error) return <Failure error={query.error} retry={query.refetch} />;
  const data = query.data;
  if (!data) return <Loading />;
  if (!data.count)
    return (
      <p className="notice">
        No records in this period. Choose different dates.
      </p>
    );
  const kind = data.kind === "cost" ? "Cost" : "Revenue";
  return (
    <>
      <Kpis data={data} />
      <Trend data={data} />
      <div className="analysis-grid">
        <Breakdown
          items={data.categories}
          title={kind + " by category"}
          currency={data.currency}
        />
        <Breakdown
          items={data.entities}
          title={kind + " by entity"}
          currency={data.currency}
        />
      </div>
    </>
  );
}
