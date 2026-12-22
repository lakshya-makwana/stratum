import {
  Bar,
  BarChart,
  ReferenceLine,
  Tooltip,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";
import { money, signed } from "@/lib/format";
import type { S } from "@/features/analysis/use-analysis";
import { ChartView } from "./table";
export function Waterfall({
  bridge,
  currency,
  title,
}: {
  bridge: S["Bridge"];
  currency: string;
  title: string;
}) {
  const { before, after, items, change } = bridge;
  const fmt = (n: number) => money(n, currency);
  const steps =
    items.length <= 14
      ? items
      : [
          ...items.slice(0, 13),
          {
            label: "Remaining groups",
            change: items.slice(13).reduce((sum, i) => sum + i.change, 0),
          },
        ];

  const bars = steps.map((i, index) => {
    const start =
      steps
        .slice(0, index)
        .reduce((total, step) => total + Math.round(step.change * 100), 0) /
      100;
    const running = Math.round((start + i.change) * 100) / 100;
    return {
      label:
        (i.change > 0 ? "+ " : i.change < 0 ? "− " : "") +
        i.label.replace(/^Cost · /, ""),
      range: [start, running],
      delta: i.change,
      fill: i.change < 0 ? "var(--decrease)" : "var(--accent)",
    };
  });
  bars.push({
    label: "Net change",
    range: [0, change],
    delta: change,
    fill: "var(--series)",
  });
  return (
    <ChartView
      title={title}
      summary={
        "A " +
        fmt(before) +
        " → B " +
        fmt(after) +
        " · Net change " +
        signed(change, currency) +
        ". Steps show cumulative change from A."
      }
      headers={["Contribution", "Period A", "Period B", "Change"]}
      rows={[
        ...items.map((i) => [
          i.label,
          fmt(i.before),
          fmt(i.after),
          signed(i.change, currency),
        ]),
        ["Total", fmt(before), fmt(after), signed(change, currency)],
      ]}
    >
      <div className="waterfall-scroll">
        <div style={{ minWidth: bars.length * 78 }}>
          <BarChart
            responsive
            width="100%"
            height={280}
            data={bars}
            margin={{ right: 16, top: 12 }}
          >
            <CartesianGrid
              vertical={false}
              stroke="var(--border)"
              strokeDasharray="3 4"
            />
            <XAxis
              dataKey="label"
              interval={0}
              tickFormatter={(s) => (s.length > 12 ? s.slice(0, 11) + "…" : s)}
              tickLine={false}
              axisLine={false}
            />
            <YAxis
              width={84}
              tickFormatter={(n) => money(n, currency, true)}
              tickLine={false}
              axisLine={false}
            />
            <ReferenceLine y={0} stroke="var(--muted)" />
            <Tooltip
              cursor={{ fill: "var(--surface-muted)" }}
              formatter={(_, __, entry) => [
                signed(Number(entry.payload.delta), currency),
                "Change",
              ]}
            />
            <Bar dataKey="range" isAnimationActive={false} maxBarSize={54} />
          </BarChart>
        </div>
      </div>
    </ChartView>
  );
}
