import { BarChart, Bar, XAxis, YAxis, ReferenceLine, Tooltip } from "recharts";
import { ChartView } from "./table";
import type { S } from "@/features/analysis/use-analysis";
import { money, signed } from "@/lib/format";

export function Tornado({ result }: { result: S["ScenarioResult"] }) {
  const { sensitivity: items, currency, measure } = result;
  const shown = items.slice(0, 10);
  const span = Math.max(...shown.map((i) => Math.abs(i.up)), 1);
  const label = measure.replace("_", " ");
  return (
    <ChartView
      title="Sensitivity"
      summary={
        "Change in " +
        label +
        " when one modeled value moves by 10%. " +
        (items.length > 10
          ? "Showing the 10 largest effects. The table includes every input."
          : "All other inputs stay fixed.")
      }
      headers={["Modeled input", "−10% effect", "+10% effect"]}
      rows={items.map((i) => [
        i.label,
        signed(i.down, currency),
        signed(i.up, currency),
      ])}
    >
      <div className="chart-key">
        <span>−10% input</span>
        <span className="secondary">+10% input</span>
      </div>
      <BarChart
        responsive
        width="100%"
        height={Math.max(165, shown.length * 30 + 45)}
        layout="vertical"
        data={shown}
        stackOffset="sign"
        margin={{ right: 32, bottom: 4 }}
      >
        <XAxis
          type="number"
          domain={[-span, span]}
          ticks={[-span, -span / 2, 0, span / 2, span]}
          tickFormatter={(n) => money(n, currency, true)}
          axisLine={false}
          tickLine={false}
        />
        <YAxis
          type="category"
          dataKey="label"
          width={116}
          axisLine={false}
          tickLine={false}
          tickFormatter={(s) => (s.length > 19 ? s.slice(0, 18) + "…" : s)}
        />
        <Tooltip
          formatter={(v) => signed(Number(v), currency)}
          cursor={{ fill: "var(--surface-muted)" }}
        />
        <Bar
          dataKey="down"
          name="−10% input"
          stackId="impact"
          barSize={14}
          fill="var(--accent)"
          isAnimationActive={false}
        />
        <Bar
          dataKey="up"
          name="+10% input"
          stackId="impact"
          barSize={14}
          fill="var(--series)"
          fillOpacity={0.5}
          stroke="var(--series)"
          strokeDasharray="3 2"
          isAnimationActive={false}
        />
        <ReferenceLine x={0} stroke="var(--muted)" />
      </BarChart>
      <details>
        <summary>How to read this chart</summary>
        <p>
          Left of zero means a decrease in {label}. Right means an increase.
          Each change uses the modeled level, including when the entered
          adjustment is zero. The fixed cost total includes its category costs
          and the absolute adjustment. Read each row separately.
        </p>
      </details>
    </ChartView>
  );
}
