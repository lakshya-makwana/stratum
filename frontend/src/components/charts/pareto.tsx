import {
  Bar,
  Line,
  ComposedChart,
  Tooltip,
  XAxis,
  YAxis,
  ReferenceLine,
} from "recharts";
import { money, percent } from "@/lib/format";
import { ChartView } from "./table";
import type { S } from "@/features/analysis/use-analysis";
export function ParetoChart({
  data,
  measure,
}: {
  data: S["Pareto"];
  measure: string;
}) {
  const { items, currency } = data;
  const title = measure + " concentration";
  const shown = items.slice(0, 20);
  return (
    <ChartView
      title={title}
      summary={
        "Period B · Bars show amounts. The line tracks cumulative share against the 80% threshold." +
        (items.length > 20
          ? " Top 20 shown. See the table for all groups."
          : "")
      }
      headers={["Group", "Amount", "Share", "Cumulative", "In first 80%"]}
      rows={items.map((i) => [
        i.label,
        money(i.amount, currency),
        percent(i.share * 100),
        percent(i.cumulative * 100),
        i.vital ? "Yes" : "No",
      ])}
    >
      <ComposedChart
        responsive
        width="100%"
        height={Math.max(210, shown.length * 34 + 80)}
        layout="vertical"
        data={shown}
        margin={{ right: 28 }}
      >
        <XAxis
          type="number"
          axisLine={false}
          tickLine={false}
          tickFormatter={(n) => money(n, currency, true)}
        />
        <XAxis
          type="number"
          xAxisId="share"
          orientation="top"
          domain={[0, 1]}
          ticks={[0, 0.2, 0.4, 0.6, 0.8, 1]}
          tickFormatter={(n) => percent(n * 100)}
          axisLine={false}
          tickLine={false}
        />
        <YAxis
          type="category"
          dataKey="label"
          width={112}
          tickFormatter={(s) => (s.length > 16 ? s.slice(0, 15) + "…" : s)}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip
          formatter={(v, n) =>
            n === "Cumulative"
              ? percent(Number(v) * 100)
              : money(Number(v), currency)
          }
          cursor={{ fill: "var(--surface-muted)" }}
        />
        <ReferenceLine
          xAxisId="share"
          x={0.8}
          stroke="var(--muted)"
          strokeDasharray="4 4"
        />
        <Bar
          dataKey="amount"
          name={measure}
          barSize={16}
          fill="var(--accent)"
          isAnimationActive={false}
        />
        <Line
          dataKey="cumulative"
          name="Cumulative"
          xAxisId="share"
          stroke="var(--series)"
          strokeWidth={2}
          dot={{ r: 4, fill: "var(--surface)" }}
          isAnimationActive={false}
        />
      </ComposedChart>
    </ChartView>
  );
}
