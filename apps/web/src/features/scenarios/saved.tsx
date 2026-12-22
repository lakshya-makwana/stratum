import { useState } from "react";
import { DataTable } from "@/components/charts/table";
import { Button } from "@/components/ui/button";
import { Failure, Loading } from "@/features/analysis/states";
import { dateLabel, money, percent } from "@/lib/format";
import type { S } from "@/features/analysis/use-analysis";
import type { useSaved } from "./use-scenarios";
import { amount, delta, labels, metrics } from "./results";
type Saved = S["SavedScenario"];
type Store = ReturnType<typeof useSaved>;

function Breakdown({ item }: { item: Saved }) {
  const { result: r, assumptions: a } = item;
  return (
    <details>
      <summary>Assumptions</summary>
      {r.measure !== "total_cost" && (
        <>
          <p>Price {percent(a.price_change_pct)}</p>
          <p>Volume {percent(a.volume_change_pct)}</p>
        </>
      )}
      {r.measure !== "revenue" && (
        <p>Fixed cost change {money(a.fixed_cost_delta, r.currency)}</p>
      )}
      {Object.entries(a.category_cost_change_pct ?? {}).map(([c, v]) => (
        <p key={c}>
          {c} {percent(v)}
        </p>
      ))}
      {r.fixed_categories.length > 0 && (
        <p>Fixed categories · {r.fixed_categories.join(", ")}</p>
      )}
    </details>
  );
}

export function SavedScenarios({
  store,
  load,
}: {
  store: Store;
  load: (item: Saved) => void;
}) {
  const { list, remove, offset, setOffset } = store;
  const [confirm, setConfirm] = useState<string>();
  const items = list.data?.items ?? [];
  const first = items[0];
  if (list.error) return <Failure error={list.error} retry={list.refetch} />;
  if (!list.data) return <Loading />;
  return (
    <section className="saved-lab">
      <header>
        <h2>Saved scenarios</h2>
        <small>{list.data.total} saved</small>
      </header>
      {!first ? (
        <p>Save a named scenario above to compare its results here.</p>
      ) : (
        <>
          <p>
            Changes use each scenario’s original baseline. Check dates and
            horizons before comparing. Loading uses current category settings.
          </p>
          <DataTable
            title="Saved scenarios"
            headers={["Comparison", ...items.map((i) => i.name)]}
            rows={[
              [
                "Baseline period",
                ...items.map(
                  ({ result: r }) =>
                    dateLabel(r.period.start) + " – " + dateLabel(r.period.end),
                ),
              ],
              ["Horizon", ...items.map((i) => i.result.horizon_days + " days")],
              ...metrics(first.result).map((k) => [
                labels[k],
                ...items.map(({ id, result: r }) => (
                  <div key={id} title={"Baseline " + amount(r, k, "baseline")}>
                    {amount(r, k, "scenario")} {delta(r, k)}
                  </div>
                )),
              ]),
              [
                "Inputs",
                ...items.map((i) => <Breakdown key={i.id} item={i} />),
              ],
              [
                "Actions",
                ...items.map((i) =>
                  confirm === i.id ? (
                    <div key={i.id}>
                      <Button
                        variant="ghost"
                        disabled={remove.isPending}
                        onClick={() => setConfirm(undefined)}
                      >
                        Cancel
                      </Button>
                      <Button
                        variant="outline"
                        disabled={remove.isPending}
                        onClick={() =>
                          remove.mutate(i.id, {
                            onSuccess: () => setConfirm(undefined),
                          })
                        }
                      >
                        Confirm delete
                      </Button>
                    </div>
                  ) : (
                    <div key={i.id}>
                      <Button
                        variant="outline"
                        aria-label={"Load " + i.name}
                        onClick={() => load(i)}
                      >
                        Load
                      </Button>
                      <Button
                        variant="ghost"
                        aria-label={"Delete " + i.name}
                        onClick={() => setConfirm(i.id)}
                      >
                        Delete
                      </Button>
                    </div>
                  ),
                ),
              ],
            ]}
          />
          {remove.error && <p role="alert">{remove.error.message}</p>}
          {offset > 0 && (
            <Button variant="ghost" onClick={() => setOffset(offset - 10)}>
              Previous
            </Button>
          )}
          {offset + items.length < list.data.total && (
            <Button variant="ghost" onClick={() => setOffset(offset + 10)}>
              Next
            </Button>
          )}
        </>
      )}
    </section>
  );
}
