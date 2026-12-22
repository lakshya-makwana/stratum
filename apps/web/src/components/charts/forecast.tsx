import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceLine,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { S } from "@/features/analysis/use-analysis";
import { dateLabel, money } from "@/lib/format";
import { ChartView } from "./table";

export function ForecastChart({
  data,
  target,
}: {
  data: S["Forecast"];
  target: string;
}) {
  const { forecast, history, currency, frequency } = data;
  const weekly = frequency === "weekly";
  const past = history.slice(weekly ? -16 : -56);
  const latest = past[past.length - 1];
  const first = forecast[0],
    last = forecast[forecast.length - 1];
  const points = [
    ...past.map((p) => ({ day: p.day, actual: p.amount })),
    ...forecast.map((p) => ({
      day: p.day,
      predicted: p.amount,
      range: [p.lower, p.upper],
    })),
  ];
  const amount = (n: number) => money(n, currency);
  const title = target.charAt(0).toUpperCase() + target.slice(1) + " forecast";
  const summary =
    "Showing " +
    past.length +
    " recent " +
    (weekly ? "weekly" : "daily") +
    " totals through " +
    dateLabel(latest.day) +
    ". Forecast " +
    dateLabel(first.day) +
    " – " +
    dateLabel(last.day) +
    ". " +
    data.interval_method +
    ".";
  return (
    <ChartView
      title={title}
      summary={summary}
      headers={[
        weekly ? "Week ending" : "Date",
        "History",
        "Forecast",
        "Lower",
        "Upper",
      ]}
      rows={[
        ...past.map((p) => [dateLabel(p.day), amount(p.amount), "—", "—", "—"]),
        ...forecast.map((p) => [
          dateLabel(p.day),
          "—",
          amount(p.amount),
          amount(p.lower),
          amount(p.upper),
        ]),
      ]}
    >
      <div className="chart-key">
        <span>History</span>
        <span className="secondary">Forecast</span>
        <span className="band">Interval</span>
      </div>
      <ComposedChart
        responsive
        width="100%"
        height={295}
        data={points}
        margin={{ right: 24, top: 10, bottom: 8 }}
      >
        <CartesianGrid
          vertical={false}
          stroke="var(--border)"
          strokeDasharray="3 4"
        />
        <XAxis
          dataKey="day"
          tickFormatter={dateLabel}
          minTickGap={28}
          tickLine={false}
          axisLine={false}
        />
        <YAxis
          width={86}
          tickLine={false}
          axisLine={false}
          tickFormatter={(v) => money(v, currency, true)}
        />
        <Tooltip
          labelFormatter={(v) => dateLabel(String(v))}
          formatter={(v) =>
            Array.isArray(v)
              ? v.map((n) => amount(Number(n))).join(" – ")
              : amount(Number(v))
          }
        />
        <ReferenceLine
          x={latest.day}
          stroke="var(--muted)"
          strokeDasharray="3 3"
        />
        <Area
          name="Interval"
          dataKey="range"
          stroke="var(--series)"
          strokeOpacity={0.45}
          fill="var(--series)"
          fillOpacity={0.2}
          isAnimationActive={false}
        />
        {forecast.length === 1 && (
          <ReferenceLine
            segment={[
              { x: first.day, y: first.lower },
              { x: first.day, y: first.upper },
            ]}
            stroke="var(--series)"
            strokeWidth={5}
            strokeOpacity={0.6}
          />
        )}
        <Line
          name="History"
          dataKey="actual"
          stroke="var(--accent)"
          strokeWidth={2}
          dot={false}
          isAnimationActive={false}
        />
        <Line
          name="Forecast"
          dataKey="predicted"
          stroke="var(--series)"
          strokeDasharray="6 4"
          strokeWidth={2.5}
          dot={{ r: 2, fill: "var(--series)" }}
          isAnimationActive={false}
        />
      </ComposedChart>
      <p>
        Intervals describe past errors. Future values can fall outside them.
        Negative bounds reflect model uncertainty.
      </p>
    </ChartView>
  );
}
