"use client";
import { useEffect } from "react";
import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { AppShell, type AnalysisView as View } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { useWorkspace, useDatasets } from "@/features/datasets/use-workspace";
import { ApiError } from "@/lib/api-client";
import { dateLabel } from "@/lib/format";
import { useDetail, type S } from "./use-analysis";
import { defaults } from "./periods";
import { Failure, Loading } from "./states";
import { Reports } from "./reports";
import { Planning } from "./planning";
import { Overview } from "./overview";
import { Diagnosis } from "./diagnosis";

import { ScenarioLab } from "@/features/scenarios/lab";
import { ForecastPanel } from "./forecast";
import { AnomalyPanel } from "./anomalies";
export function AnalysisPage({
  id,
  theme,
  view,
}: {
  id: string;
  theme: string;
  view: View;
}) {
  const account = useWorkspace(),
    list = useDatasets(),
    detail = useDetail(id);
  const router = useRouter();
  const error = account.error ?? detail.error ?? list.error;
  useEffect(() => {
    if (error instanceof ApiError && error.status === 401)
      router.replace("/login");
  }, [error, router]);
  return (
    <AppShell
      theme={theme}
      email={account.data?.email}
      workspace={account.data?.name}
      dataset={id}
      view={view}
    >
      <main className="analysis">
        {error ? (
          <Failure
            error={error}
            retry={() => {
              void account.refetch();
              void detail.refetch();
              void list.refetch();
            }}
          />
        ) : detail.data && list.data ? (
          <Dashboard d={detail.data} items={list.data.items} view={view} />
        ) : (
          <Loading />
        )}
      </main>
    </AppShell>
  );
}
export function Dashboard({
  demo = false,
  d,
  items,
  view,
}: {
  demo?: boolean;
  d: S["Detail"];
  items: S["Summary"][];
  view: View;
}) {
  const router = useRouter();
  return (
    <>
      <div className="analysis-head">
        <div>
          <h1>
            {view === "scenarios"
              ? "Scenario Lab"
              : view.charAt(0).toUpperCase() + view.slice(1)}
          </h1>
          <p>
            {dateLabel(d.date_min)} – {dateLabel(d.date_max)} ·{" "}
            {d.row_count.toLocaleString("en-IN")} records
          </p>
        </div>
        <select
          aria-label="Dataset"
          value={d.id}
          onChange={(e) =>
            router.push(
              (demo ? "/demo/" : "/datasets/") + e.target.value + "/" + view,
            )
          }
        >
          {items.map((i) => (
            <option key={i.id} value={i.id}>
              {i.name}
            </option>
          ))}
        </select>
      </div>
      {d.source === "synthetic" && (
        <aside className="synthetic">
          <strong>Synthetic data</strong> Seasonality, anomalies and overruns
          were deliberately generated.
        </aside>
      )}
      {d.source === "public" && (
        <aside className="notice">Public dataset · {d.name}</aside>
      )}
      {view === "reports" ? (
        <Reports id={d.id} demo={demo} />
      ) : view === "risk" || view === "optimization" ? (
        <Planning id={d.id} key={d.id + view} risk={view === "risk"} />
      ) : view === "scenarios" ? (
        <ScenarioLab demo={demo} key={d.id} dataset={d} />
      ) : view === "forecast" ? (
        <ForecastPanel key={d.id} dataset={d} />
      ) : view === "anomalies" ? (
        <AnomalyPanel key={d.id} dataset={d} />
      ) : (
        <PeriodPanel d={d} view={view} />
      )}
    </>
  );
}
function PeriodPanel({ d, view }: { d: S["Detail"]; view: View }) {
  const search = useSearchParams(),
    path = usePathname(),
    router = useRouter();
  const diag = view === "diagnosis",
    hasCosts = Object.keys(d.categories).length > 0;
  const initial = defaults(d.date_min, d.date_max);
  const range = {
    start: search.get("start") || (diag ? initial.start : d.date_min),
    end: search.get("end") || d.date_max,
  };
  const earlier = {
    start_a: search.get("start_a") || initial.start_a,
    end_a: search.get("end_a") || initial.end_a,
  };
  const by = search.get("by") === "entity" ? "entity" : "category";
  const kind =
    hasCosts &&
    (!d.capabilities.has_revenue || search.get("kind") !== "revenue")
      ? "cost"
      : "revenue";
  const freq = search.get("freq") || "monthly";
  function apply(form: FormData) {
    const params = new URLSearchParams();
    form.forEach((v, k) => params.set(k, String(v)));
    router.push(path + "?" + params, { scroll: false });
  }
  const dates = (values: Record<string, string>, label: string) => (
    <fieldset>
      <legend>{label}</legend>
      {Object.entries(values).map(([k, v]) => (
        <input
          type="date"
          required
          key={k}
          name={k}
          min={d.date_min}
          max={d.date_max}
          defaultValue={v}
          aria-label={label + (k.startsWith("start") ? " start" : " end")}
        />
      ))}
    </fieldset>
  );
  return (
    <>
      <form className="filters" key={search.toString() + d.id} action={apply}>
        {diag && dates(earlier, "Period A")}
        {dates(range, diag ? "Period B" : "Period")}
        {!diag && (
          <label>
            Interval
            <select name="freq" defaultValue={freq}>
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
            </select>
          </label>
        )}
        <label>
          {diag ? "Measure" : "Breakdown"}
          <select name="kind" defaultValue={kind}>
            {hasCosts && <option value="cost">Cost</option>}
            {!!d.capabilities.has_revenue && (
              <option value="revenue">Revenue</option>
            )}
          </select>
        </label>
        {diag && (
          <label>
            Group by
            <select name="by" defaultValue={by}>
              <option value="category">Category</option>
              <option value="entity">Entity</option>
            </select>
          </label>
        )}
        <Button type="submit">Apply</Button>
        <a href={path}>Reset</a>
      </form>
      {diag ? (
        <Diagnosis
          dataset={d}
          selection={{ ...range, by, kind }}
          earlier={earlier}
        />
      ) : (
        <Overview id={d.id} selection={{ ...range, kind, freq }} />
      )}
    </>
  );
}
