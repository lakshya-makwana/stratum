const day = 86400000;
function shift(value: string, offset: number) {
  return new Date(Date.parse(value) + day * offset).toISOString().slice(0, 10);
}
export function defaults(min: string, max: string) {
  const days = Math.round((Date.parse(max) - Date.parse(min)) / day) + 1;
  const half = Math.max(1, Math.floor(days / 2));
  const start = shift(max, 1 - half);
  return {
    start,
    end: max,
    start_a: shift(min, days === 1 ? 0 : days % 2),
    end_a: days === 1 ? min : shift(start, -1),
  };
}
