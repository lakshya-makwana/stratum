import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { money, dateLabel } from "@/lib/format";
import type { S } from "@/features/analysis/use-analysis";
import { ChartView } from "./table";
export function Trend({ data }: { data: S["Overview"] }) {
  const { costs, revenues, currency } = data;
  const points = (costs.length ? costs : revenues).map(({ day }, i) => ({
    day,
    cost: costs[i]?.amount,
    revenue: revenues[i]?.amount,
  }));
  const peak = points.reduce((a, b) =>
    (a.cost ?? a.revenue ?? 0) > (b.cost ?? b.revenue ?? 0) ? a : b,
  );
  const label = costs.length ? "Cost" : "Revenue";
  const display = (n: number) => money(n, currency, true);
  return (
    <ChartView
      title="Financial trend"
      summary={
        label +
        " peaked at " +
        money(peak.cost ?? peak.revenue ?? 0, currency) +
        " in the interval starting " +
        dateLabel(peak.day) +
        ". Gaps count as zero."
      }
      headers={[
        "Starting",
        ...(costs.length ? ["Cost"] : []),
        ...(revenues.length ? ["Revenue"] : []),
      ]}
      rows={points.map((p) => [
        dateLabel(p.day),
        ...(p.cost === undefined ? [] : [money(p.cost, currency)]),
        ...(p.revenue === undefined ? [] : [money(p.revenue, currency)]),
      ])}
    >
      <div className="chart-key">
        {!!costs.length && <span>Cost</span>}
        {!!revenues.length && <span className="secondary">Revenue</span>}
      </div>
      <ComposedChart
        responsive
        width="100%"
        height={270}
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
          minTickGap={38}
          tickLine={false}
          axisLine={false}
        />
        <YAxis
          tickFormatter={display}
          width={86}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip
          labelFormatter={(v) => dateLabel(String(v))}
          formatter={(v) => money(Number(v), currency)}
        />
        {!!costs.length && (
          <Area
            name="Cost"
            dataKey="cost"
            stroke="var(--accent)"
            strokeWidth={2.5}
            fill="var(--accent)"
            fillOpacity={0.09}
            dot={points.length === 1}
            isAnimationActive={false}
          />
        )}
        {!!revenues.length && (
          <Line
            name="Revenue"
            dataKey="revenue"
            stroke="var(--series)"
            strokeDasharray="6 4"
            strokeWidth={2.5}
            dot={points.length === 1}
            isAnimationActive={false}
          />
        )}
      </ComposedChart>
    </ChartView>
  );
}
