import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { request } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import type { S } from "./use-analysis";
import { Failure, Loading } from "./states";

const choices = [
  "Quality",
  "Diagnosis",
  "Forecast",
  "Anomalies",
  "Scenarios",
  "Risk",
];
function display(value: string | number | null) {
  return typeof value === "number"
    ? value.toLocaleString("en-IN", { maximumFractionDigits: 4 })
    : (value ?? "—");
}
export function Reports({ id, demo }: { id: string; demo: boolean }) {
  const [selected, set] = useState(choices);
  const base =
    "/api/v1/" +
    (demo ? "demo/" : "") +
    "datasets/" +
    encodeURIComponent(id) +
    "/report";
  const params =
    "?" + new URLSearchParams(selected.map((s) => ["sections", s]));
  const preview = useQuery({
    queryKey: [base, params],
    enabled: selected.length > 0,
    queryFn: () => request(base + params, "GET") as Promise<S["Report"]>,
  });
  return (
    <section className="planning">
      <fieldset>
        <legend>Report sections</legend>
        <div className="choices">
          {choices.map((key) => (
            <label className="section-choice" key={key}>
              <input
                type="checkbox"
                checked={selected.includes(key)}
                onChange={() =>
                  set(
                    choices.filter((s) =>
                      s === key ? !selected.includes(s) : selected.includes(s),
                    ),
                  )
                }
              />
              {key}
            </label>
          ))}
        </div>
        <p>
          All reports include assumptions and limitations. Risk uses the default
          simulation settings.
        </p>
      </fieldset>
      {!selected.length ? (
        <p>Select at least one section.</p>
      ) : preview.error ? (
        <Failure error={preview.error} retry={() => void preview.refetch()} />
      ) : preview.data ? (
        <>
          <div className="choices">
            {["pdf", "xlsx"].map((ext) => (
              <Button asChild key={ext}>
                <a href={base + "." + ext + params} download>
                  Download {ext === "pdf" ? "PDF" : "Excel"}
                </a>
              </Button>
            ))}
          </div>
          <article>
            <h2>Preview · {preview.data.title}</h2>
            <p>{preview.data.subtitle}</p>
            {Object.entries(preview.data.sections).map(([name, rows]) => (
              <section key={name}>
                <h3>{name}</h3>
                <div className="plan-scroll">
                  <table aria-label={name}>
                    <tbody>
                      {rows.map((row, i) => (
                        <tr key={i}>
                          <th scope="row">{display(row[0])}</th>
                          {row.slice(1).map((v, j) => (
                            <td key={j}>{display(v)} </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            ))}
          </article>
        </>
      ) : (
        <Loading />
      )}
    </section>
  );
}
