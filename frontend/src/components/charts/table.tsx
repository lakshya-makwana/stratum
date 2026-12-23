import { useState, type ReactNode } from "react";
import { useTable } from "@tanstack/react-table";
import { ChartNoAxesCombined, Table2 } from "lucide-react";
import { Button } from "@/components/ui/button";
type Rows = { headers: string[]; rows: ReactNode[][] };
export function DataTable({ headers, rows, title }: Rows & { title: string }) {
  const columns = headers.map((header, i) => ({
    id: String(i) + header,
    accessorFn: (row: ReactNode[]) => row[i],
  }));
  const table = useTable({ features: {}, data: rows, columns });
  return (
    <div className="table-scroll">
      <table aria-label={title}>
        <thead>
          <tr>
            {headers.map((h, i) => (
              <th key={String(i) + h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {table.getRowModel().rows.map((row) => (
            <tr key={row.id}>
              {row.getAllCells().map((cell) => (
                <td key={cell.id}>{cell.getValue<ReactNode>()}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function ChartView({
  title,
  summary,
  children,
  ...table
}: Rows & { title: string; summary: string; children: ReactNode }) {
  const [show, setShow] = useState(false);
  return (
    <section className="chart-view">
      <header>
        <h2>{title}</h2>
        <Button
          variant="ghost"
          aria-label={(show ? "Show chart for " : "Show table for ") + title}
          onClick={() => setShow(!show)}
        >
          {show ? <ChartNoAxesCombined size={16} /> : <Table2 size={16} />}
          {show ? "Chart" : "Table"}
        </Button>
      </header>
      <p>{summary}</p>
      {show ? <DataTable title={title} {...table} /> : children}
    </section>
  );
}
