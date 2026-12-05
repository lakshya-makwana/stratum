import { describe, expect, it } from 'vitest';
import { financials, scenario, initialAssumptions, profitBridge, forecast, forYear, monthly, change, comparableYears } from '../src/domain';
import type { Entry } from '../src/domain';
import { makeDemo } from '../src/demo';
import { exportLedger, importLedger, parseCSV } from '../src/csv';
import { buildReport } from '../src/report';
import { MAX_UPLOAD_BYTES, MAX_LEDGER_ROWS } from '../src/limits';
const rows: Entry[] = [
 { id: '1', date: '2025-01-01', kind: 'sale', category: 'Test', product: 'A', quantity: 1, revenue: 10000, cogs: 6000, expense: 0, cost_behavior: '' },
 { id: '2', date: '2025-01-02', kind: 'sale', category: 'Test', product: 'A', quantity: 2, revenue: 20000, cogs: 12000, expense: 0, cost_behavior: '' },
 { id: '3', date: '2025-01-01', kind: 'expense', category: 'Logistics', product: '', quantity: 0, revenue: 0, cogs: 0, expense: 2000, cost_behavior: 'variable' },
 { id: '4', date: '2025-01-01', kind: 'expense', category: 'Rent', product: '', quantity: 0, revenue: 0, cogs: 0, expense: 3000, cost_behavior: 'fixed' },
];
const fixture = { ...makeDemo(), entries: rows };
describe('financial correctness', () => {
 it('reconciles the hand-calculated financial fixture in integer cents', () => {
  const m = financials(rows);
  expect(m).toMatchObject({ revenue: 30000, cogs: 18000, gross: 12000, contribution: 10000, profit: 7000 });
  expect(m.margin).toBeCloseTo(23.333333);
 });
 it('returns unavailable ratios on empty or zero denominators', () => { expect(financials([]).margin).toBeNull(); expect(change(100, 0)).toBeNull(); });
 it('preserves baseline at zero change and excludes investment from operating expenses', () => {
  const m = financials(rows);
  expect(scenario(m, initialAssumptions)).toEqual(m);
  expect(scenario(m, { ...initialAssumptions, investment: 50 }).profit).toBe(7000);
 });
 it('calculates independent volume, price, costs and recurring expenses correctly', () => {
  const m = scenario(financials(rows), { volume: 10, price: 5, unitCost: 10, variableCost: -5, fixedReduction: 20, recurring: 10, investment: 500 });
  expect(m).toMatchObject({ revenue: 34650, cogs: 21780, variable: 2090, fixed: 3400, profit: 7380 });
 });
 it('rejects invalid assumptions', () => {
  for (const a of [{ volume: -100 }, { fixedReduction: 101 }, { investment: -1 }, { price: NaN }]) expect(() => scenario(financials(rows), { ...initialAssumptions, ...a })).toThrow();
 });
 it('reconciles each profit bridge component to the total movement', () => {
  const d = makeDemo(), now = financials(forYear(d, 2025)), before = financials(forYear(d, 2024));
  expect(profitBridge(now, before).reduce((n, c) => n + c.value, 0)).toBe(now.profit - before.profit);
  expect(now.revenue).toBeGreaterThan(before.revenue); expect(now.profit).toBeLessThan(before.profit);
 });
 it('requires twelve observed sales months in both years before a year comparison', () => {
  const d = makeDemo(); expect(comparableYears(d, 2025)).toBe(true);
  d.entries = d.entries.filter(e => !e.date.startsWith('2024-03'));
  expect(comparableYears(d, 2025)).toBe(false);
 });
 it('does not fill absent monthly records as observed data', () => { expect(monthly(fixture, 2025)[1].present).toBe(false); });
});
describe('CSV contract', () => {
 const csv = exportLedger(fixture);
 it('round trips exact cents, quoted commas, quotes and multiline text', () => {
  const d = { ...fixture, entries: rows.map((e, i) => i === 0 ? { ...e, product: 'A, "quoted"\nitem' } : e) };
  expect(importLedger(exportLedger(d), 'test.csv', true).entries).toEqual(d.entries);
 });
 it('handles BOM, CRLF and trailing blank records', () => { expect(importLedger('\uFEFF' + csv.replaceAll('\n', '\r\n') + '\r\n\r\n', 'fixture.csv', true).entries).toEqual(rows); });
 it('rejects duplicate IDs, missing headers and malformed quoting', () => {
  expect(() => importLedger(csv + '\n' + csv.split('\n')[1], 'bad', true)).toThrow('duplicated');
  expect(() => importLedger('id,date\n1,2025-01-01', 'bad', true)).toThrow('columns');
  expect(() => parseCSV('"open')).toThrow('unclosed');
  expect(() => parseCSV('"closed"junk')).toThrow('unexpected');
 });
 it('rejects impossible dates, invalid numbers, unknown fields and inconsistent rows atomically', () => {
  expect(() => importLedger(csv.replace('2025-01-01', '2025-02-30'), 'bad', true)).toThrow('valid date');
  expect(() => importLedger(csv.replace('"100.00"', '"NaN"'), 'bad', true)).toThrow('nonnegative');
  expect(() => importLedger(csv.replace('revenue', 'amount'), 'bad', true)).toThrow('columns');
  expect(() => importLedger(csv.replace('"sale"', '"expense"'), 'bad', true)).toThrow('Expenses require');
 });
 it('rejects invalid completeness and supports intentionally partial sales-only imports', () => {
  const onlySales = exportLedger({ ...fixture, entries: rows.slice(0, 2) });
  expect(() => importLedger(onlySales, 'sales.csv', true)).toThrow('coverage');
  expect(importLedger(onlySales, 'sales.csv', false).expensesComplete).toBe(false);
 });
 it('accepts a valid file larger than the former 5 MB cap', () => {
  const long = 'x'.repeat(6 * 1024 * 1024);
  const large = csv.replace('\"Test\"', '\"' + long + '\"');
  expect(importLedger(large, 'large.csv', true).entries).toHaveLength(4);
 });
 it('enforces bounded upload and row counts', () => {
  expect(() => importLedger('x'.repeat(MAX_UPLOAD_BYTES + 1), 'large', false)).toThrow('50 MB');
  expect(() => importLedger('id\n' + 'a\n'.repeat(MAX_LEDGER_ROWS + 1), 'large', false)).toThrow('50,000');
 });
});
describe('temporal baseline evaluation', () => {
 it('uses observations preceding each target and produces the next three months', () => {
  const f = forecast(makeDemo(), 2025);
  expect(f.supported).toBe(true);
  if (!f.supported) return;
  expect(f.lastPredictions[0]).toBe(f.values[f.values.length - 7]);
  expect(f.seasonalPredictions[0]).toBe(f.values[f.values.length - 18]);
  expect(f.next.map(p => p.month)).toEqual(['Jan 2026', 'Feb 2026', 'Mar 2026']);
  const lastError = f.actual.reduce((s, v, i) => s + Math.abs(v - f.lastPredictions[i]), 0) / 6;
  const seasonalError = f.actual.reduce((s, v, i) => s + Math.abs(v - f.seasonalPredictions[i]), 0) / 6;
  expect(f.lastMae).toBeCloseTo(lastError);
  expect(f.seasonalMae).toBeCloseTo(seasonalError);
  expect(f.selected).toBe(seasonalError < lastError ? 'Seasonal naive' : 'Last observed month');
 });
 it('rejects insufficient history and missing months rather than imputing zero', () => {
  expect(forecast(fixture, 2025).supported).toBe(false);
  const d = makeDemo(); d.entries = d.entries.filter(e => !e.date.startsWith('2024-03'));
  expect(forecast(d, 2025)).toMatchObject({ supported: false, reason: expect.stringContaining('missing months') });
 });
 it('does not include future years in earlier forecast origins', () => { expect(forecast(makeDemo(), 2024).supported).toBe(false); });
});
describe('evidence export', () => {
 it('labels synthetic and projected results and preserves the investment separation', () => {
  const report = buildReport(fixture, 2025, { ...initialAssumptions, investment: 50 });
  expect(report).toContain('SYNTHETIC DEMONSTRATION'); expect(report).toContain('stratum-finance-v1');
  expect(report).toContain('not realized'); expect(report).toContain('separate from operating profit');
 });
 it('does not report unsupported operating-profit results for partial uploads', () => {
  const report = buildReport({ ...fixture, expensesComplete: false }, 2025, initialAssumptions);
  expect(report).toContain('Operating profit and recommendations are unavailable');
  expect(report).not.toContain('Projected operating profit:');
 });
});
