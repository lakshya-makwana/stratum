import { useState } from "react";
import { signed } from "@/lib/format";
import { useController, useFormContext } from "react-hook-form";
import type { S } from "@/features/analysis/use-analysis";
import { Button } from "@/components/ui/button";
import type { Inputs } from "./inputs";

type Lever =
  | "price_change_pct"
  | "volume_change_pct"
  | "fixed_cost_delta"
  | `costs.${number}`;
function Adjustment({
  name,
  label,
  unit = "%",
  hint,
  span = 100,
}: {
  name: Lever;
  label: string;
  unit?: string;
  hint?: string;
  span?: number;
}) {
  const { control } = useFormContext<Inputs>();
  const { field } = useController({ control, name });
  const value = Number.isFinite(field.value) ? field.value : 0;
  const [previous, setPrevious] = useState<number | null>(null);
  const difference =
    previous === null ? 0 : Number((value - previous).toFixed(2));
  const absolute = name === "fixed_cost_delta";
  const range = Math.max(span, Math.abs(value));
  return (
    <div
      className="adjustment"
      onFocus={() => setPrevious(value)}
      onBlur={() => setPrevious(null)}
    >
      <label htmlFor={name}>
        {label}
        <small>
          {difference !== 0
            ? (absolute
                ? signed(difference, unit, true)
                : (difference > 0 ? "+" : "") + difference + " pp") +
              " from previous"
            : hint}
        </small>
      </label>
      <div className="numeric">
        <input
          id={name}
          type="number"
          step="any"
          min={absolute ? -1e15 : -100}
          max={absolute ? 1e15 : 10000}
          {...field}
          value={Number.isFinite(field.value) ? field.value : ""}
          onChange={(e) => field.onChange(e.target.valueAsNumber)}
          aria-label={label + " (" + unit + ")"}
        />
        <span>{unit}</span>
      </div>
      <input
        type="range"
        aria-label={label + " slider"}
        min={absolute ? -range : -100}
        max={range}
        step={absolute ? Math.max(1, Math.round(span / 100)) : 0.5}
        value={value}
        onChange={(e) => field.onChange(e.target.valueAsNumber)}
      />
    </div>
  );
}

export function PeriodControls({ dataset: d }: { dataset: S["Detail"] }) {
  const { register } = useFormContext<Inputs>();
  return (
    <div className="filters">
      <label>
        Baseline start
        <input
          type="date"
          min={d.date_min}
          max={d.date_max}
          {...register("start")}
        />
      </label>
      <label>
        Baseline end
        <input
          type="date"
          min={d.date_min}
          max={d.date_max}
          {...register("end")}
        />
      </label>
      <label>
        Horizon (days)
        <input
          type="number"
          min={1}
          max={36500}
          step={1}
          {...register("horizon_days", { valueAsNumber: true })}
        />
      </label>
    </div>
  );
}

export function Controls({
  dataset,
  reset,
  result,
}: {
  dataset: S["Detail"];
  reset: () => void;
  result?: S["ScenarioResult"];
}) {
  const costs = Object.entries(dataset.categories);
  const revenue = !!dataset.capabilities.has_revenue;
  return (
    <section className="levers">
      <header>
        <h2>Assumptions</h2>
        <Button variant="ghost" onClick={reset}>
          Reset
        </Button>
      </header>
      {revenue ? (
        <>
          <Adjustment label="Price" name="price_change_pct" />
          <Adjustment label="Volume" name="volume_change_pct" />
        </>
      ) : (
        <p>
          Cost-only mode. Add revenue records to model price, volume, profit and
          margin.
        </p>
      )}
      {costs.length ? (
        <>
          <Adjustment
            label="Fixed cost change"
            name="fixed_cost_delta"
            unit={
              result?.currency ?? (dataset.source === "public" ? "GBP" : "INR")
            }
            span={Math.max(
              100,
              Math.round((result?.baseline.total_cost ?? 1000) / 1000) * 100,
            )}
          />
          <h3>Cost by category</h3>
          <div className="cost-sliders">
            {costs.map(([name, behaviour], i) => (
              <Adjustment
                key={name}
                name={`costs.${i}`}
                label={name}
                hint={behaviour}
              />
            ))}
          </div>
          <a href={"/datasets?dataset=" + dataset.id}>Edit cost behaviour</a>
        </>
      ) : (
        <p>Revenue only. Add cost records to model profit and margin.</p>
      )}
    </section>
  );
}
