const indian = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 });
const short = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 1 });
const calendar = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});
export function dateLabel(day: string) {
  return calendar
    .format(new Date(day + "T00:00:00Z"))
    .replace(" Sept ", " Sep ");
}
export function money(value: number | null, currency = "INR", compact = false) {
  if (value === null) return "—";
  if (currency !== "INR")
    return new Intl.NumberFormat("en-GB", {
      style: "currency",
      currency,
      notation: compact ? "compact" : "standard",
      maximumFractionDigits: 2,
    }).format(value);
  const amount = Math.abs(value);
  const prefix = value < 0 ? "−₹" : "₹";
  if (compact && amount >= 1e7)
    return prefix + short.format(amount / 1e7) + " Cr";
  if (compact && amount >= 1e5)
    return prefix + short.format(amount / 1e5) + " L";
  return prefix + indian.format(amount);
}
export function percent(n: number | null) {
  return n === null ? "—" : indian.format(n) + "%";
}
export function signed(n: number, currency: string, compact = false) {
  return (n > 0 ? "+" : "") + money(n, currency, compact);
}
