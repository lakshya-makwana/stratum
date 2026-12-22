import { z } from "zod";
import type { S } from "@/features/analysis/use-analysis";

const percentage = z.number().min(-100).max(10000);
export const inputs = z
  .object({
    start: z.iso.date(),
    end: z.iso.date(),
    horizon_days: z.number().int().min(1).max(36500),
    price_change_pct: percentage,
    volume_change_pct: percentage,
    fixed_cost_delta: z.number().min(-1e15).max(1e15),
    costs: z.array(percentage),
  })
  .refine((v) => v.start <= v.end, "Start must be on or before end.");
export type Inputs = z.infer<typeof inputs>;

export function draft(
  dataset: Pick<S["Detail"], "date_min" | "date_max" | "categories">,
  values: Partial<S["Assumptions"]> = {},
): Inputs {
  return {
    start: values.start ?? dataset.date_min,
    end: values.end ?? dataset.date_max,
    horizon_days: values.horizon_days ?? 365,
    price_change_pct: values.price_change_pct ?? 0,
    volume_change_pct: values.volume_change_pct ?? 0,
    fixed_cost_delta: values.fixed_cost_delta ?? 0,
    costs: Object.keys(dataset.categories).map(
      (name) => values.category_cost_change_pct?.[name] ?? 0,
    ),
  };
}

export function assumptions(values: Inputs, names: string[]): S["Assumptions"] {
  const { costs, ...rest } = values;
  return {
    ...rest,
    category_cost_change_pct: Object.fromEntries(
      names
        .map((name, i) => [name, costs[i]])
        .filter(([, value]) => value !== 0),
    ),
  };
}
