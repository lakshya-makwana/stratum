"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter, useSearchParams } from "next/navigation";
import { Button } from "@/components/ui/button";
import { request } from "@/lib/api-client";
import type { components } from "@/lib/api-types";
type S = components["schemas"];
const base = "/api/v1/datasets";
function Report({ q }: { q: S["Quality"] }) {
  return (
    <section>
      <h3>Quality review</h3>
      <p>
        {q.accepted} accepted · {q.rejected.length} rejected
      </p>
      {q.rejected.length > 0 && (
        <details>
          <summary>Rejected file rows</summary>
          {q.rejected.join(", ")}
        </details>
      )}
      {q.checks.map((c) => (
        <div className="data-row" key={c.label}>
          <span>
            {c.label} · {c.count}{" "}
            {c.examples.length > 0 && " · rows " + c.examples.join(", ")}
          </span>
          <strong>{c.severity}</strong>
        </div>
      ))}
      {Object.entries(q.merges).map(([a, b]) => (
        <p key={a}>
          Check whether {a} and {b} belong together.
        </p>
      ))}
      <p className="muted">Warnings are retained. Failed rows are excluded.</p>
    </section>
  );
}
function Details({ id }: { id: string }) {
  const url = base + "/" + encodeURIComponent(id);
  const query = useQuery({
    queryKey: ["dataset", id],
    queryFn: () => request(url, "GET") as Promise<S["Detail"]>,
  });
  const save = useMutation({
    mutationFn: (body: { category: string; behaviour: string }) =>
      request(url + "/categories", "POST", body),
    onSuccess: () => query.refetch(),
  });
  const d = query.data;
  if (query.error)
    return (
      <Button onClick={() => query.refetch()}>
        {query.error.message} Retry
      </Button>
    );
  if (!d) return <div className="skeleton" />;
  return (
    <section>
      <h2>{d.name}</h2>
      <p>
        {d.source === "synthetic"
          ? "Synthetic · Includes planted anomalies and overruns"
          : d.source}{" "}
        · {d.row_count} rows · {d.date_min} – {d.date_max}
      </p>
      <div>
        <Button asChild>
          <a href={"/datasets/" + d.id + "/overview"}>Overview</a>
        </Button>{" "}
        <Button variant="outline" asChild>
          <a href={"/datasets/" + d.id + "/diagnosis"}>Diagnosis</a>
        </Button>{" "}
        <Button variant="outline" asChild>
          <a href={"/datasets/" + d.id + "/forecast"}>Forecast</a>
        </Button>{" "}
        <Button variant="outline" asChild>
          <a href={"/datasets/" + d.id + "/anomalies"}>Anomalies</a>
        </Button>{" "}
        <Button variant="outline" asChild>
          <a href={"/datasets/" + d.id + "/scenarios"}>Scenario Lab</a>
        </Button>{" "}
        {["Optimization", "Risk", "Reports"].map((label) => (
          <Button key={label} variant="outline" asChild>
            <a href={"/datasets/" + d.id + "/" + label.toLowerCase()}>
              {label}
            </a>
          </Button>
        ))}
      </div>
      <h3>Capabilities</h3>
      {Object.entries(d.capabilities).map(([k, v]) => (
        <div className="data-row" key={k}>
          {k.replaceAll("_", " ")}
          <strong>{typeof v === "boolean" ? (v ? "Yes" : "No") : v}</strong>
        </div>
      ))}
      {Object.keys(d.categories).length > 0 && <h3>Cost behaviour</h3>}
      {Object.entries(d.categories).map(([category, value]) => (
        <label key={category} className="data-row">
          {category}
          <select
            disabled={save.isPending}
            value={value}
            onChange={(e) =>
              save.mutate({ category, behaviour: e.target.value })
            }
          >
            <option value="variable">Variable</option>
            <option value="fixed">Fixed</option>
          </select>
        </label>
      ))}
      {save.error && <p role="alert">{save.error.message}</p>}
      <Report q={d.quality} />
    </section>
  );
}
export function Centre({ items }: { items: S["Summary"][] }) {
  const id = useSearchParams().get("dataset");
  const router = useRouter();
  const client = useQueryClient();
  const [file, setFile] = useState<File>();
  const [name, setName] = useState("");
  const [preview, setPreview] = useState<S["Preview"]>();
  const [mapping, setMapping] = useState<Record<string, string>>({});
  const [day, setDay] = useState(true);
  const [report, setReport] = useState<S["Quality"]>();
  const [seed, setSeed] = useState(42);
  const run = useMutation({
    mutationFn: async (action: string) => {
      const body = new FormData();
      if (file) body.set("file", file);
      body.set("name", name);
      body.set("dayfirst", String(day));
      if (action !== "preview") body.set("mapping", JSON.stringify(mapping));
      if (action === "preview") {
        const p = (await request(
          base + "/preview",
          "POST",
          body,
        )) as S["Preview"];
        setPreview(p);
        setMapping(p.mapping);
        return;
      }
      if (action === "review") {
        setReport(
          (await request(base + "/preview", "POST", body)) as S["Quality"],
        );
        return;
      }
      const d = (await (action === "generate"
        ? request(base + "/synthetic?seed=" + seed, "POST")
        : request(base, "POST", body))) as S["Detail"];
      await client.invalidateQueries({ queryKey: ["datasets"] });
      setFile(undefined);
      setPreview(undefined);
      setReport(undefined);
      router.push("/datasets?dataset=" + d.id);
    },
  });
  if (id)
    return (
      <div className="centre">
        <Button variant="outline" onClick={() => router.push("/datasets")}>
          All datasets
        </Button>
        <Details id={id} />
      </div>
    );
  return (
    <div className="centre">
      {!items.length && <h3>No datasets yet</h3>}
      {items.map((d) => (
        <a key={d.id} className="data-row" href={"/datasets?dataset=" + d.id}>
          {d.name} · {d.source}
          <span>{d.row_count} rows →</span>
        </a>
      ))}
      <fieldset disabled={run.isPending}>
        {!preview ? (
          <>
            <h3>Import a file</h3>
            <p>CSV or XLSX · INR · up to 20 MB · first sheet only</p>
            <input
              type="file"
              aria-label="Choose file"
              accept=".csv,.xlsx"
              onChange={(e) => {
                const f = e.target.files?.[0];
                setFile(f);
                setName(f?.name ?? "");
              }}
            />
            <Button disabled={!file} onClick={() => run.mutate("preview")}>
              Map columns
            </Button>
            <h3>Synthetic site operations</h3>
            <p>
              Generate two years of sample records with planted anomalies and
              overruns.
            </p>
            <label>
              Seed{" "}
              <input
                type="number"
                min="0"
                value={seed}
                onChange={(e) => setSeed(Number(e.target.value))}
              />
            </label>
            <Button
              variant="outline"
              disabled={!Number.isInteger(seed) || seed < 0}
              onClick={() => run.mutate("generate")}
            >
              Generate synthetic data
            </Button>
          </>
        ) : report ? (
          <>
            <Report q={report} />
            <Button variant="outline" onClick={() => setReport(undefined)}>
              Back to mapping
            </Button>
            <Button
              disabled={!report.accepted}
              onClick={() => run.mutate("import")}
            >
              Import {report.accepted} rows
            </Button>
          </>
        ) : (
          <>
            <label>
              Dataset name
              <input
                className="input"
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </label>
            {[
              "occurred_on",
              "amount",
              "category",
              "entity",
              "kind",
              "quantity",
              "unit",
            ].map((k) => (
              <label className="data-row" key={k}>
                {k.replace("_", " ")}
                <select
                  value={mapping[k] ?? ""}
                  onChange={(e) => {
                    const m = { ...mapping };
                    if (e.target.value) m[k] = e.target.value;
                    else delete m[k];
                    setMapping(m);
                  }}
                >
                  <option value="">
                    {["occurred_on", "amount"].includes(k)
                      ? "Required"
                      : "Skip"}
                  </option>
                  {preview.columns.map((c, i) => (
                    <option key={c} value={c}>
                      {c} · {preview.sample[0]?.[i]}
                    </option>
                  ))}
                </select>
              </label>
            ))}
            <label>
              <input
                type="checkbox"
                checked={day}
                onChange={(e) => setDay(e.target.checked)}
              />{" "}
              Day first for ambiguous dates
            </label>
            <Button variant="outline" onClick={() => setPreview(undefined)}>
              Change file
            </Button>
            <Button
              disabled={!name.trim()}
              onClick={() => run.mutate("review")}
            >
              Review quality
            </Button>
          </>
        )}
      </fieldset>
      {run.isPending && <p role="status">Processing records…</p>}
      {run.error && (
        <p className="error-message" role="alert">
          {run.error.message}
        </p>
      )}
    </div>
  );
}
