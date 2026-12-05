export const money = (cents: number, compact = false) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: compact ? 1 : 0, ...(compact ? { notation: 'compact' as const } : {}) }).format(cents / 100);
export const number = (value: number, decimals = 0) => new Intl.NumberFormat('en-IN', { maximumFractionDigits: decimals }).format(value);
export const percent = (value: number | null, signed = false) => value === null ? 'N/A' : `${signed && value > 0 ? '+' : ''}${value.toFixed(1)}%`;
export function download(name: string, content: string, type = 'text/markdown') {
  const url = URL.createObjectURL(new Blob([content], { type: `${type};charset=utf-8` }));
  const link = document.createElement('a'); link.href = url; link.download = name; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
