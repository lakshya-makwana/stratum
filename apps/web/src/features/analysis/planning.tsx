import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { request } from "@/lib/api-client";
import { money, percent } from "@/lib/format";
import { Button } from "@/components/ui/button";
import type { S } from "./use-analysis";

function field(
  label: string,
  name: string,
  value?: number,
  min = 0,
  max = 1e12,
  step = "any",
) {
  return (
    <label>
      {label}
      <input
        type="number"
        required={name !== "threshold"}
        name={name}
        defaultValue={value}
        min={min}
        max={max}
        step={step}
      />
    </label>
  );
}
export function Planning({ id, risk }: { id: string; risk: boolean }) {
  const [crew, setCrew] = useState(false);
  const root = "/api/v1/datasets/" + encodeURIComponent(id);
  return (
    <section className="planning">
      {risk ? (
        <Risk url={root + "/risk/monte-carlo"} />
      ) : (
        <>
          <div className="choices">
            {["Budget", "Workforce"].map((tab, i) => (
              <Button
                key={tab}
                variant={crew === Boolean(i) ? "default" : "outline"}
                aria-pressed={crew === Boolean(i)}
                onClick={() => setCrew(Boolean(i))}
              >
                {tab}
              </Button>
            ))}
          </div>
          <Optimizer
            key={String(crew)}
            crew={crew}
            url={root + "/optimize/" + (crew ? "workforce" : "budget")}
          />
        </>
      )}
    </section>
  );
}
function Optimizer({ crew, url }: { crew: boolean; url: string }) {
  const [count, change] = useState(2);
  const history = useQuery({
    queryKey: [url],
    enabled: crew,
    retry: false,
    queryFn: () => request(url, "POST", {}) as Promise<S["Plan"]>,
  });
  const run = useMutation({
    mutationFn: (body: unknown) =>
      request(url, "POST", body) as Promise<S["Plan"]>,
  });
  const result = run.data ?? history.data;
  if (crew && history.isPending)
    return <p role="status">Reading daily wages…</p>;
  if (history.error) return <p role="alert">{history.error.message}</p>;
  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          const read = (key: string) => Number(data.get(key));
          run.mutate(
            crew
              ? {
                  requirements: Object.fromEntries(
                    Object.keys(history.data?.requirements ?? {}).map((key) => [
                      key,
                      read(key),
                    ]),
                  ),
                }
              : {
                  budget: read("budget"),
                  channels: Array.from({ length: count }, (_, i) => ({
                    name: String(data.get("name" + i)),
                    minimum: read("min" + i),
                    maximum: read("max" + i),
                    segments: [0, 1].map((j) => ({
                      capacity: read("cap" + i + j),
                      rate: read("rate" + i + j),
                    })),
                  })),
                },
          );
        }}
      >
        <h2>{crew ? "Daily staffing" : "Channel allocation"}</h2>
        <p className="synthetic">
          Assumptions ·{" "}
          {crew
            ? "Edit worker-days by site and skill. Each worker supplies one day or their historical average if higher. Overrides scale historical shares within capacity."
            : "Edit the example inputs in INR. Enter returns per rupee in descending order. The baseline splits funds equally within limits."}
        </p>
        {crew ? (
          <details>
            <summary>Adjust historical requirements</summary>
            <div className="choices">
              {Object.entries(history.data?.requirements ?? {}).map(
                ([key, v]) => (
                  <div key={key}>{field(key, key, v)}</div>
                ),
              )}
            </div>
          </details>
        ) : (
          <>
            {field("Total budget", "budget", 100000)}
            {Array.from({ length: count }, (_, i) => (
              <fieldset key={i}>
                <legend>Channel {i + 1} · assumptions</legend>
                <div className="choices">
                  <label>
                    Name
                    <input
                      name={"name" + i}
                      defaultValue={"Channel " + (i + 1)}
                      required
                      maxLength={80}
                    />
                  </label>
                  {field("Minimum", "min" + i, 0)}
                  {field("Maximum", "max" + i, 100000)}
                </div>
                {[0, 1].map((j) => (
                  <div className="choices" key={j}>
                    {field(
                      "Segment " + (j + 1) + " capacity",
                      "cap" + i + j,
                      j ? 40000 : 60000,
                    )}
                    {field("Return per ₹", "rate" + i + j, j ? 1 : i ? 2 : 4)}
                  </div>
                ))}
              </fieldset>
            ))}
            <div className="choices">
              <Button
                type="button"
                variant="outline"
                disabled={count >= 30}
                onClick={() => change(count + 1)}
              >
                Add channel
              </Button>
              <Button
                type="button"
                variant="ghost"
                disabled={count <= 1}
                onClick={() => change(count - 1)}
              >
                Remove last
              </Button>
            </div>
          </>
        )}
        <Button disabled={run.isPending}>
          {run.isPending ? "Solving…" : "Optimize plan"}
        </Button>
      </form>
      {run.error ? (
        <p role="alert">{run.error.message}</p>
      ) : result ? (
        <Comparison plan={result} crew={crew} />
      ) : (
        <p>Run the optimizer to compare allocations.</p>
      )}
    </>
  );
}
function Comparison({ plan: p, crew }: { plan: S["Plan"]; crew: boolean }) {
  const max = Math.max(1, ...p.rows.flatMap((r) => [r.plan, r.baseline]));
  return (
    <article>
      <h2>{crew ? "Daily wage cost" : "Modeled return"}</h2>
      <p>
        Baseline {money(p.baseline)} → Plan {money(p.objective)} ·{" "}
        {p.improvement < 0.005
          ? "No improvement possible"
          : "Improvement " + money(p.improvement)}
      </p>
      <div className="plan-scroll">
        <table>
          <thead>
            <tr>
              <th>{crew ? "Site · skill · crew" : "Channel"}</th>
              {crew && <th>Daily wage</th>}
              <th>Baseline</th>
              <th>Plan</th>
            </tr>
          </thead>
          <tbody>
            {p.rows.map((r) => (
              <tr key={r.name}>
                <th>{r.name}</th>
                {crew && <td>{money(r.rate ?? null)}</td>}
                {[r.baseline, r.plan].map((v, i) => (
                  <td key={i}>
                    {crew ? v.toFixed(3) + " days" : money(v)}
                    <span
                      className="plan-bar"
                      style={{
                        width: (100 * v) / max + "%",
                        background: i ? "var(--accent)" : "var(--series)",
                      }}
                    />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </article>
  );
}
function Risk({ url }: { url: string }) {
  const run = useMutation({
    mutationFn: (body: S["Simulation"]) =>
      request(url, "POST", body) as Promise<S["Risk"]>,
  });
  const r = run.data,
    b = run.variables?.budget;
  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const d = new FormData(e.currentTarget);
          run.mutate({
            budget: d.get("threshold") ? Number(d.get("threshold")) : null,
            horizon_days: Number(d.get("days")),
            simulations: Number(d.get("runs")),
            seed: Number(d.get("seed")),
          });
        }}
      >
        <h2>Spending distribution</h2>
        <p>
          Assumptions · Each draw samples a complete observed day with
          replacement. Future patterns may differ.
        </p>
        <div className="choices">
          {field("Horizon (days)", "days", 30, 1, 365, "1")}
          {field("Simulations", "runs", 10000, 1, 20000, "1")}
          {field("Seed", "seed", 42, 0, 4294967295, "1")}
          {field("Budget (₹, optional)", "threshold")}
        </div>
        <Button disabled={run.isPending}>
          {run.isPending ? "Sampling…" : "Run simulation"}
        </Button>
      </form>
      {run.error ? (
        <p role="alert">{run.error.message}</p>
      ) : r ? (
        <article>
          <h2>
            {run.variables?.horizon_days}-day cost · {r.days} observed days
          </h2>
          {r.warning && <p className="synthetic">{r.warning}</p>}
          <div className="choices">
            {Object.entries({
              Mean: r.mean,
              P5: r.p5,
              P50: r.p50,
              P95: r.p95,
            }).map(([label, value]) => (
              <p key={label}>
                {label}
                <br />
                <strong>{money(value)}</strong>
              </p>
            ))}
          </div>
          <Histogram r={r} budget={b ?? null} />
          <p>
            {r.exceedance === null
              ? "Enter a budget to estimate exceedance."
              : "Above " +
                money(b ?? null) +
                " · " +
                percent(100 * r.exceedance)}{" "}
          </p>
          <p>
            {r.loss === null
              ? "Add revenue to estimate loss."
              : "Probability of loss · " + percent(100 * r.loss)}
          </p>
        </article>
      ) : (
        <p>Run a simulation to see the range of possible costs.</p>
      )}
    </>
  );
}
function Histogram({ r, budget }: { r: S["Risk"]; budget: number | null }) {
  const min = r.edges[0],
    max = r.edges[r.edges.length - 1],
    peak = Math.max(...r.counts);
  return (
    <figure>
      <div className="distribution">
        {r.counts.map((n, i) => (
          <span
            key={i}
            title={
              money(r.edges[i]) +
              " – " +
              money(r.edges[i + 1]) +
              " · " +
              n +
              " runs"
            }
            style={{ height: (100 * n) / peak + "%" }}
          />
        ))}
        {budget !== null && (
          <i
            style={{
              left:
                Math.max(
                  0,
                  Math.min(100, (100 * (budget - min)) / (max - min)),
                ) + "%",
            }}
          />
        )}
      </div>
      <figcaption>
        {money(min)} – {money(max)} · Frequency by cost{" "}
        {budget !== null &&
          " · Budget marker " +
            (budget < min
              ? "below range"
              : budget > max
                ? "above range"
                : money(budget))}
      </figcaption>
    </figure>
  );
}
