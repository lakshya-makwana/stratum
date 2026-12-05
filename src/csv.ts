import type { Dataset, Entry } from './domain';
import { MAX_UPLOAD_BYTES, MAX_UPLOAD_MB, MAX_LEDGER_ROWS } from './limits';
export const HEADERS = ['id', 'date', 'kind', 'category', 'product', 'quantity', 'revenue', 'cogs', 'expense', 'cost_behavior'];
export class ImportError extends Error { constructor(public issues: string[]) { super(issues.join('\n')); } }
// RFC-style quoted fields, including escaped quotes and multiline fields; no external parser required.
export function parseCSV(text: string): string[][] {
  const rows: string[][] = []; let row: string[] = [], cell = '', quoted = false, endedQuote = false;
  const input = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < input.length; i++) {
    const char = input[i];
    if (quoted) {
      if (char === '"') { if (input[i + 1] === '"') { cell += '"'; i++; } else { quoted = false; endedQuote = true; } }
      else cell += char;
    } else if (char === '"') {
      if (cell.length || endedQuote) throw new ImportError(['Malformed CSV: unexpected quote.']);
      quoted = true;
    } else if (char === ',') { row.push(cell); cell = ''; endedQuote = false; }
    else if (char === '\n' || char === '\r') {
      if (char === '\r' && input[i + 1] === '\n') i++;
      row.push(cell); if (row.some(c => c.trim() !== '')) rows.push(row);
      row = []; cell = ''; endedQuote = false;
    } else {
      if (endedQuote) throw new ImportError(['Malformed CSV: unexpected content after a closing quote.']);
      cell += char;
    }
  }
  if (quoted) throw new ImportError(['Malformed CSV: unclosed quoted field.']);
  row.push(cell); if (row.some(c => c.trim() !== '')) rows.push(row);
  return rows;
}
export function importLedger(text: string, name: string, expensesComplete: boolean): Dataset {
  if (new TextEncoder().encode(text).length > MAX_UPLOAD_BYTES) throw new ImportError([`File exceeds the ${MAX_UPLOAD_MB} MB limit.`]);
  const [rawHeaders, ...rows] = parseCSV(text);
  if (!rawHeaders || !rows.length) throw new ImportError(['The file needs a header and at least one data row.']);
  if (rows.length > MAX_LEDGER_ROWS) throw new ImportError([`The browser preview supports up to ${MAX_LEDGER_ROWS.toLocaleString('en-US')} rows.`]);
  const headers = rawHeaders.map(h => h.trim());
  const missing = HEADERS.filter(h => !headers.includes(h));
  if (missing.length || new Set(headers).size !== headers.length || headers.some(h => !HEADERS.includes(h))) throw new ImportError([`Use exactly these columns: ${HEADERS.join(', ')}.`]);
  const issues: string[] = [], entries: Entry[] = [], ids = new Set<string>();
  rows.forEach((row, i) => {
    const label = `Row ${i + 2}`;
    const fail = (message: string) => { if (issues.length < 50) issues.push(`${label}: ${message}`); };
    if (row.length !== headers.length) { fail('Column count does not match the header.'); return; }
    const obj = Object.fromEntries(headers.map((h, j) => [h, row[j].trim()]));
    const errorsBefore = issues.length;
    if (!obj.id || ids.has(obj.id)) fail('ID is missing or duplicated.');
    ids.add(obj.id);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(obj.date) || Number.isNaN(Date.parse(obj.date)) || new Date(obj.date).toISOString().slice(0, 10) !== obj.date) fail('Use a valid date in YYYY-MM-DD format.');
    if (!['sale', 'expense'].includes(obj.kind)) fail('kind must be sale or expense.');
    if (!obj.category) fail('Category is required.');
    const numeric = ['quantity', 'revenue', 'cogs', 'expense'] as const;
    for (const key of numeric) if (!/^\d+(\.\d{1,2})?$/.test(obj[key]) || !Number.isFinite(Number(obj[key])) || Number(obj[key]) > 1e8) fail(`${key} must be a nonnegative number with at most two decimal places (maximum 100 million).`);
    const [quantity, revenue, cogs, expense] = numeric.map(k => Number(obj[k]));
    if (obj.kind === 'sale' && (!obj.product || quantity <= 0 || expense !== 0 || obj.cost_behavior !== '')) fail('Sales require a product and positive quantity, with expense 0 and empty cost_behavior.');
    if (obj.kind === 'expense' && (quantity !== 0 || revenue !== 0 || cogs !== 0 || !['fixed', 'variable'].includes(obj.cost_behavior))) fail('Expenses require fixed/variable cost_behavior and quantity, revenue, cogs of 0.');
    if (issues.length === errorsBefore) entries.push({ ...obj, kind: obj.kind as Entry['kind'], quantity, revenue: Math.round(revenue * 100), cogs: Math.round(cogs * 100), expense: Math.round(expense * 100), cost_behavior: obj.cost_behavior as Entry['cost_behavior'] } as Entry);
  });
  if (issues.length) throw new ImportError(issues);
  if (!entries.some(e => e.kind === 'sale')) throw new ImportError(['At least one sales row is required.']);
  if (expensesComplete && !entries.some(e => e.kind === 'expense')) throw new ImportError(['Expense coverage cannot be confirmed without expense rows.']);
  // Stable content identifier (not a security hash); raw uploaded data is held only in memory.
  let hash = 2166136261;
  for (const c of text) hash = Math.imul(hash ^ c.charCodeAt(0), 16777619);
  return { id: `csv-${(hash >>> 0).toString(16)}-${expensesComplete ? 'complete' : 'partial'}`, name: name.replace(/\.csv$/i, ''), synthetic: false, currency: 'INR', entries, expensesComplete };
}
export function exportLedger(d: Dataset) {
  const escape = (value: string | number) => `"${String(value).replaceAll('"', '""')}"`;
  return [HEADERS.join(','), ...d.entries.map(e => HEADERS.map(k => {
    const value = e[k as keyof Entry];
    return escape(['revenue', 'cogs', 'expense'].includes(k) ? (Number(value) / 100).toFixed(2) : value);
  }).join(','))].join('\n');
}
