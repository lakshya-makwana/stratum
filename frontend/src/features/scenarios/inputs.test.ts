import { expect, it } from "vitest";
import { assumptions, draft, inputs } from "./inputs";

const dataset = {
  date_min: "2025-01-01",
  date_max: "2025-12-31",
  categories: { "A.B": "variable", "Hourly [2]": "fixed" },
};

it("restores saved category names literally and leaves unchanged costs out of the request", () => {
  const original = draft(dataset, {
    category_cost_change_pct: { "Hourly [2]": -4 },
  });
  expect(original.costs).toEqual([0, -4]);
  const body = assumptions(original, Object.keys(dataset.categories));
  expect(body.category_cost_change_pct).toEqual({ "Hourly [2]": -4 });
  expect(draft(dataset, body)).toEqual(original);
  expect(body.horizon_days).toBe(365);
});
it("blocks invalid adjustments, reversed dates and incomplete edits", () => {
  const values = draft(dataset);
  for (const change of [
    { end: "2024-01-01" },
    { horizon_days: 0 },
    { costs: [-101, 0] },
    { price_change_pct: NaN },
  ]) {
    expect(inputs.safeParse({ ...values, ...change }).success).toBe(false);
  }
  expect(inputs.safeParse({ ...values, volume_change_pct: -100 }).success).toBe(
    true,
  );
});
