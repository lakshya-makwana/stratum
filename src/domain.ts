export type Entry = {
  id: string; date: string; kind: 'sale' | 'expense'; category: string; product: string;
  quantity: number; revenue: number; cogs: number; expense: number; cost_behavior: 'fixed' | 'variable' | '';
};
export type Dataset = { id: string; name: string; synthetic: boolean; currency: 'INR'; entries: Entry[]; expensesComplete: boolean };
export type Metrics = { revenue: number; cogs: number; variable: number; fixed: number; units: number; gross: number; contribution: number; profit: number; margin: number | null };
export type Assumptions = { volume: number; price: number; unitCost: number; variableCost: number; fixedReduction: number; recurring: number; investment: number };
export const initialAssumptions: Assumptions = { volume: 0, price: 0, unitCost: 0, variableCost: 0, fixedReduction: 0, recurring: 0, investment: 0 };
export const METHOD_VERSION = 'stratum-finance-v1';
export const sum = (values: number[]) => values.reduce((a, b) => a + b, 0);
export const years = (d: Dataset) => [...new Set(d.entries.map(e => Number(e.date.slice(0, 4))))].sort((a, b) => b - a);
export function financials(entries: Entry[]): Metrics {
  const revenue = sum(entries.map(e => e.revenue));
  const cogs = sum(entries.map(e => e.cogs));
  const variable = sum(entries.filter(e => e.cost_behavior === 'variable').map(e => e.expense));
  const fixed = sum(entries.filter(e => e.cost_behavior === 'fixed').map(e => e.expense));
  const units = sum(entries.map(e => e.quantity));
  const gross = revenue - cogs, contribution = gross - variable, profit = contribution - fixed;
  return { revenue, cogs, variable, fixed, units, gross, contribution, profit, margin: revenue > 0 ? profit / revenue * 100 : null };
}
export const forYear = (d: Dataset, year: number) => d.entries.filter(e => Number(e.date.slice(0, 4)) === year);
export const change = (current: number, previous: number): number | null => previous > 0 ? (current - previous) / previous * 100 : null;
export function scenario(base: Metrics, a: Assumptions): Metrics {
  if ([a.volume, a.price, a.unitCost, a.variableCost].some(v => !Number.isFinite(v) || v <= -100) || !Number.isFinite(a.fixedReduction) || a.fixedReduction < 0 || a.fixedReduction > 100 || !Number.isFinite(a.recurring) || !Number.isFinite(a.investment) || a.recurring < 0 || a.investment < 0) throw new Error('Invalid scenario assumptions.');
  const revenue = Math.round(base.revenue * (1 + a.volume / 100) * (1 + a.price / 100));
  const cogs = Math.round(base.cogs * (1 + a.volume / 100) * (1 + a.unitCost / 100));
  const variable = Math.round(base.variable * (1 + a.volume / 100) * (1 + a.variableCost / 100));
  const fixed = Math.round(base.fixed * (1 - a.fixedReduction / 100)) + Math.round(a.recurring * 100);
  const gross = revenue - cogs, contribution = gross - variable, profit = contribution - fixed;
  return { revenue, cogs, variable, fixed, units: base.units * (1 + a.volume / 100), gross, contribution, profit, margin: revenue > 0 ? profit / revenue * 100 : null };
}
export function monthly(d: Dataset, year: number) {
  return Array.from({ length: 12 }, (_, i) => {
    const prefix = `${year}-${String(i + 1).padStart(2, '0')}`;
    const rows = d.entries.filter(e => e.date.startsWith(prefix));
    return { month: new Date(Date.UTC(year, i, 1)).toLocaleDateString('en', { month: 'short', timeZone: 'UTC' }), ...financials(rows), present: rows.length > 0 };
  });
}
export function categories(entries: Entry[]) {
  return [...new Set(entries.filter(e => e.kind === 'sale').map(e => e.category))].map(name => {
    const m = financials(entries.filter(e => e.kind === 'sale' && e.category === name));
    return { name, ...m };
  }).sort((a, b) => b.revenue - a.revenue);
}
export function profitBridge(now: Metrics, before: Metrics) {
  return [
    { name: 'Revenue', value: now.revenue - before.revenue },
    { name: 'Cost of goods', value: before.cogs - now.cogs },
    { name: 'Variable expenses', value: before.variable - now.variable },
    { name: 'Fixed expenses', value: before.fixed - now.fixed },
  ];
}
// Baselines only: compare on identical expanding-origin holdouts. No fitted ML or intervals are claimed.
export function forecast(d: Dataset, throughYear: number, product = '') {
  const rows = d.entries.filter(e => e.kind === 'sale' && Number(e.date.slice(0, 4)) <= throughYear && (!product || e.product === product));
  const totals = new Map<string, number>();
  for (const e of rows) totals.set(e.date.slice(0, 7), (totals.get(e.date.slice(0, 7)) ?? 0) + e.quantity);
  const keys = [...totals.keys()].sort();
  if (keys.length < 18) return { supported: false as const, reason: 'At least 18 consecutive observed months are required for this monthly baseline comparison.' };
  const index = (s: string) => Number(s.slice(0, 4)) * 12 + Number(s.slice(5, 7));
  if (keys.some((k, i) => i > 0 && index(k) !== index(keys[i - 1]) + 1)) return { supported: false as const, reason: 'Sales contain missing months. Complete the history before forecasting; missing records are not treated as zero.' };
  const values = keys.map(k => totals.get(k)!);
  const start = values.length - 6;
  const actual = values.slice(start);
  const lastPredictions = actual.map((_, j) => values[start + j - 1]);
  const seasonalPredictions = actual.map((_, j) => values[start + j - 12]);
  const mae = (p: number[]) => sum(actual.map((a, i) => Math.abs(a - p[i]))) / actual.length;
  const lastMae = mae(lastPredictions), seasonalMae = mae(seasonalPredictions);
  const seasonal = seasonalMae < lastMae;
  const predictions = seasonal ? seasonalPredictions : lastPredictions;
  const total = sum(actual);
  const wape = total > 0 ? sum(actual.map((a, i) => Math.abs(a - predictions[i]))) / total * 100 : null;
  const final = keys.at(-1)!;
  const next = Array.from({ length: 3 }, (_, i) => {
    const date = new Date(Date.UTC(Number(final.slice(0, 4)), Number(final.slice(5, 7)) + i, 1));
    return { month: date.toLocaleDateString('en', { month: 'short', year: 'numeric', timeZone: 'UTC' }), units: seasonal ? values[values.length - 12 + i] : values.at(-1)! };
  });
  return { supported: true as const, keys, values, actual, lastPredictions, seasonalPredictions, lastMae, seasonalMae, wape, selected: seasonal ? 'Seasonal naive' : 'Last observed month', next };
}

export function comparableYears(d: Dataset, year: number): boolean {
  const observed = (y: number) => new Set(forYear(d, y).filter(e => e.kind === 'sale').map(e => e.date.slice(5, 7))).size;
  return observed(year) === 12 && observed(year - 1) === 12;
}
