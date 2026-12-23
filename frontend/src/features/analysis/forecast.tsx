import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { z } from "zod";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/charts/table";
import { ForecastChart } from "@/components/charts/forecast";
import { ApiError } from "@/lib/api-client";
import { money, dateLabel, percent } from "@/lib/format";
import { Loading, Failure, Missing } from "./states";
import { type S, useAnalysis } from "./use-analysis";

const schema = z.object({
  target: z.string().min(1),
  window: z.enum([
    "daily-7",
    "daily-14",
    "daily-28",
    "weekly-1",
    "weekly-2",
    "weekly-4",
  ]),
});
type Options = z.infer<typeof schema>;
const names: Record<string, string> = {
  naive: "Naive",
  seasonal_naive: "Seasonal naive",
  linear_calendar: "Calendar regression",
  moving_average: "Moving average",
  gradient_boosting: "Gradient boosting",
};

function Controls({
  initial,
  categories,
  revenue,
}: {
  initial: Options;
  categories: string[];
  revenue: string[];
}) {
  const path = usePathname(),
    router = useRouter();
  const { register, handleSubmit } = useForm<Options>({
    resolver: zodResolver(schema),
    defaultValues: initial,
  });
  return (
    <form
      className="filters"
      onSubmit={handleSubmit((values) =>
        router.push(path + "?" + new URLSearchParams(values), {
          scroll: false,
        }),
      )}
    >
      <label>
        Target
        <select {...register("target")}>
          {!!categories.length && <option value="cost">Total cost</option>}
          {!!revenue.length && <option value="revenue">Total revenue</option>}
          {!!categories.length && (
            <optgroup label="Cost by category">
              {categories.map((c) => (
                <option key={c} value={"category:" + c}>
                  {c}
                </option>
              ))}
            </optgroup>
          )}
          {revenue.length > 1 && (
            <optgroup label="Revenue by category">
              {revenue.map((c) => (
                <option key={c} value={"revenue:" + c}>
                  {c}
                </option>
              ))}
            </optgroup>
          )}
        </select>
      </label>
      <label>
        Horizon
        <select {...register("window")}>
          <optgroup label="Daily totals">
            {[7, 14, 28].map((n) => (
              <option key={n} value={"daily-" + n}>
                {n} days
              </option>
            ))}
          </optgroup>
          <optgroup label="Weekly totals">
            {[1, 2, 4].map((n) => (
              <option key={n} value={"weekly-" + n}>
                {n} {n === 1 ? "week" : "weeks"}
              </option>
            ))}
          </optgroup>
        </select>
      </label>
      <Button type="submit">Run forecast</Button>
      <a href={path}>Reset</a>
    </form>
  );
}

export function ForecastPanel({ dataset }: { dataset: S["Detail"] }) {
  const params = useSearchParams(),
    categories = Object.keys(dataset.categories).sort();
  const initial: Options = {
    target: params.get("target") || (categories.length ? "cost" : "revenue"),
    window: schema.shape.window.catch("daily-14").parse(params.get("window")),
  };
  const [frequency, horizon] = initial.window.split("-");
  const target =
    initial.target.startsWith("revenue:") || initial.target === "revenue"
      ? "revenue"
      : "cost";
  const category = initial.target.includes(":")
    ? initial.target.slice(initial.target.indexOf(":") + 1)
    : undefined;
  const enough = Number(dataset.capabilities.history_days) >= 56;
  const query = useAnalysis(
    dataset.id,
    "forecast",
    {
      frequency,
      horizon,
      target,
      ...(category ? { category } : {}),
    },
    enough,
  );
  if (!enough)
    return (
      <Missing>
        Forecasting needs at least 56 days of history. Add more dated records.
      </Missing>
    );
  const error = query.error;
  return (
    <>
      <Controls
        key={params.toString()}
        initial={initial}
        categories={categories}
        revenue={dataset.revenue_categories}
      />
      {error instanceof ApiError && error.code === "capability_unavailable" ? (
        <Missing>{error.message}</Missing>
      ) : error ? (
        <Failure error={error} retry={query.refetch} />
      ) : query.data ? (
        <Results
          data={query.data}
          target={category ? category + " " + target : target}
          synthetic={dataset.source === "synthetic"}
        />
      ) : (
        <Loading />
      )}
    </>
  );
}

function Results({
  data,
  target,
  synthetic,
}: {
  data: S["Forecast"];
  target: string;
  synthetic: boolean;
}) {
  const { models, chosen, forecast, history, currency } = data;
  const selected = models.find((m) => m.model === chosen);
  const total = forecast.reduce((sum, p) => sum + p.amount, 0);
  if (!selected || !forecast.length)
    return (
      <Missing>
        No validation windows available. Add more history or shorten the
        horizon.
      </Missing>
    );
  return (
    <>
      <div className="verdict" role="status">
        <strong>{names[chosen]}</strong> {data.verdict}
      </div>
      <dl className="metrics">
        <div>
          <dt>Forecast total</dt>
          <dd title={money(total, currency)}>{money(total, currency, true)}</dd>
        </div>
        <div>
          <dt>Mean absolute error</dt>
          <dd>{money(selected.mae, currency, true)}</dd>
        </div>
        <div>
          <dt>Scaled error</dt>
          <dd>{selected.mase?.toFixed(3) ?? "—"}</dd>
        </div>
        <div>
          <dt>Validation windows</dt>
          <dd>{selected.folds.length}</dd>
        </div>
      </dl>
      <ForecastChart data={data} target={target} />
      <section className="control">
        <h2>Model comparison</h2>
        <p>
          Each model predicts the next {forecast.length}{" "}
          {data.frequency === "daily"
            ? "days"
            : forecast.length === 1
              ? "week"
              : "weeks"}{" "}
          from earlier observations. Lower errors are better.
        </p>
        <DataTable
          title="Model comparison"
          headers={["Model", "MAE", "RMSE", "MASE", "MAPE"]}
          rows={models.map((m) => [
            m.model === chosen ? (
              <strong key="model">{names[m.model]} · Selected</strong>
            ) : (
              names[m.model]
            ),
            money(m.mae, currency),
            money(m.rmse, currency),
            m.mase?.toFixed(3) ?? "—",
            percent(m.mape),
          ])}
        />
        <details>
          <summary>How the model is selected</summary>
          <p>
            MAE averages absolute errors. RMSE gives larger misses more weight.
            MASE divides each window’s MAE by the average absolute change in
            training. The lowest-MAE model must also beat the last-value
            baseline on MASE. Ties or an undefined scale keep the baseline.
          </p>
          <p>
            MAPE is unavailable when any validation value is zero. Constant
            training data makes MASE unavailable. Seasonal naive needs two full
            cycles in every training window. Missing dates within the target
            history count as zero.
          </p>
          {synthetic && data.frequency === "daily" && (
            <Seasonality points={history} currency={currency} />
          )}
        </details>
        <details>
          <summary>Validation windows for {names[chosen]}</summary>
          <DataTable
            title="Validation windows"
            headers={["Trained through", "From", "To", "MAE", "RMSE", "MASE"]}
            rows={selected.folds.map((f) => [
              dateLabel(f.train_end),
              dateLabel(f.start),
              dateLabel(f.end),
              money(f.mae, currency),
              money(f.rmse, currency),
              f.mase?.toFixed(3) ?? "—",
            ])}
          />
        </details>
      </section>
    </>
  );
}

function Seasonality({
  points,
  currency,
}: {
  points: S["Point"][];
  currency: string;
}) {
  function average(sunday: boolean) {
    const group = points.filter(
      (p) => (new Date(p.day).getUTCDay() === 0) === sunday,
    );
    return money(
      group.reduce((sum, p) => sum + p.amount, 0) / group.length,
      currency,
    );
  }
  return (
    <p>
      Synthetic history averages {average(true)} on Sundays and {average(false)}{" "}
      on other days. The generator deliberately reduces Sunday staffing. These
      results describe simulated operations only.
    </p>
  );
}
