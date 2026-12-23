import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { DataTable } from "@/components/charts/table";
import { ApiError } from "@/lib/api-client";
import { dateLabel, money } from "@/lib/format";
import { Loading, Failure, Missing } from "./states";
import { type S, useAnalysis } from "./use-analysis";

const detectors = {
  robust_zscore: "Robust z-score",
  isolation_forest: "Isolation forest",
};
const pageSize = 50;
function RecordDetails({
  record: r,
  currency,
}: {
  record: S["Flag"];
  currency: string;
}) {
  return (
    <details className="flag-details">
      <summary>Record {r.ref}</summary>
      <dl>
        <dt>Date</dt>
        <dd>{dateLabel(r.occurred_on)}</dd>
        <dt>Entity</dt>
        <dd>{r.entity}</dd>
        <dt>Category</dt>
        <dd>{r.category}</dd>
        <dt>Type</dt>
        <dd>{r.kind}</dd>
        <dt>Amount</dt>
        <dd>{money(r.amount, currency)}</dd>
        <dt>Quantity</dt>
        <dd>
          {r.quantity ?? "—"} {r.unit}
        </dd>
        <dt>Unit price</dt>
        <dd>
          {money(
            r.quantity && r.quantity > 0 ? r.amount / r.quantity : null,
            currency,
          )}
        </dd>
        <dt>Group median</dt>
        <dd>
          {money(r.median, currency)} · {r.group_size} records
        </dd>
        <dt>Robust z-score</dt>
        <dd>{r.zscore?.toFixed(3) ?? "Undefined"}</dd>
        <dt>Forest score</dt>
        <dd>{r.forest_score.toFixed(3)}</dd>
      </dl>
    </details>
  );
}

function Flags({
  data,
  offset,
  href,
}: {
  data: S["Anomalies"];
  offset: number;
  href: (offset: number) => string;
}) {
  const { flags, total, eligible, currency } = data;
  if (!flags.length)
    return (
      <p className="notice">
        No flags on this page. <a href="?offset=0">Review all detectors</a> or
        select another dataset.
      </p>
    );
  return (
    <section className="flag-list">
      <div className="analysis-head">
        <h2>Flagged records</h2>
        <p>
          {offset + 1}–{offset + flags.length} of{" "}
          {total.toLocaleString("en-IN")} flags ·{" "}
          {eligible.toLocaleString("en-IN")} eligible records
        </p>
      </div>
      <DataTable
        title="Flagged records"
        headers={[
          "Record",
          "Date",
          "Amount (" + currency + ")",
          "Percentile",
          "Detector",
          "Reason",
        ]}
        rows={flags.map((r) => [
          <RecordDetails key={r.ref} record={r} currency={currency} />,
          dateLabel(r.occurred_on),
          money(r.amount, currency),
          r.score.toFixed(2),
          <span key="detectors">
            {r.detectors.map((d) => (
              <span key={d} className="detector">
                {detectors[d]}
              </span>
            ))}
          </span>,
          r.reason,
        ])}
      />
      <nav aria-label="Flag pages">
        {offset > 0 && (
          <a href={href(Math.max(0, offset - pageSize))}>Previous</a>
        )}
        {offset + flags.length < total && (
          <a href={href(offset + pageSize)}>Next</a>
        )}
      </nav>
    </section>
  );
}

export function AnomalyPanel({ dataset }: { dataset: S["Detail"] }) {
  const path = usePathname(),
    router = useRouter(),
    search = useSearchParams();
  const filter = search.get("detector") || "";
  const detector = Object.hasOwn(detectors, filter) ? filter : "";
  const offset = Math.max(0, Math.floor(Number(search.get("offset")) || 0));
  const params: Record<string, string> = {
    offset: String(offset),
    limit: String(pageSize),
  };
  if (detector) params.detector = detector;
  const enough = dataset.row_count >= 14;
  const query = useAnalysis(dataset.id, "anomalies", params, enough);
  const error = query.error;
  if (!enough)
    return (
      <Missing>
        Anomaly detection needs at least 14 records in one entity and category.
        Add more records.
      </Missing>
    );
  return (
    <>
      <div className="filters">
        <label>
          Detector
          <select
            value={detector}
            onChange={(e) =>
              router.push(
                path + (e.target.value ? "?detector=" + e.target.value : ""),
                { scroll: false },
              )
            }
          >
            <option value="">All detectors</option>
            {Object.entries(detectors).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <p>Expand a record to inspect the source values and scores.</p>
      </div>
      <details className="findings">
        <summary>How flags are ranked</summary>
        <p>
          Only entity and category groups with 14 or more records qualify. The
          robust z-score flags amounts at least 3.5 scaled deviations from the
          group median. With zero median absolute deviation, this score is
          unavailable.
        </p>
        <p>
          Isolation forest looks for unusual combinations of amount, weekday,
          robust score and available quantities and unit prices. It uses a 2%
          contamination setting. Ranking uses the highest percentile among
          detectors that flagged the record. A high rank is a reason to review
          the entry, not a probability of error.
        </p>
      </details>
      {error instanceof ApiError && error.code === "capability_unavailable" ? (
        <Missing>{error.message}</Missing>
      ) : error ? (
        <Failure error={error} retry={query.refetch} />
      ) : query.data ? (
        <Flags
          key={search.toString()}
          data={query.data}
          offset={offset}
          href={(value) =>
            path +
            "?" +
            new URLSearchParams({ ...params, offset: String(value) })
          }
        />
      ) : (
        <Loading />
      )}
    </>
  );
}
