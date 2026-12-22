"use client";
import { useQuery } from "@tanstack/react-query";
import { AppShell, type AnalysisView } from "@/components/app-shell";
import { apiGet } from "@/lib/api-client";
import { Dashboard } from "./page";
import { useDetail } from "./use-analysis";
import { Failure, Loading } from "./states";

export function Demo({
  id,
  view,
  theme,
}: {
  id?: string;
  view: AnalysisView;
  theme: string;
}) {
  const list = useQuery({
    queryKey: ["demo-list"],
    queryFn: () => apiGet("/api/v1/demo/datasets"),
  });
  const selected = id ?? list.data?.items[0]?.id;
  return (
    <AppShell
      demo
      dataset={selected}
      theme={theme}
      view={view}
      workspace="Demo workspace"
    >
      <main className="analysis">
        <aside className="notice">
          Read-only demo · Site operations are synthetic. Retail sales come from
          the public UCI Online Retail dataset. Changes are temporary.
        </aside>
        {list.error ? (
          <Failure error={list.error} retry={() => void list.refetch()} />
        ) : !list.data ? (
          <Loading />
        ) : !selected ? (
          <p>No demo datasets have been seeded.</p>
        ) : (
          <DemoDashboard id={selected} items={list.data.items} view={view} />
        )}
      </main>
    </AppShell>
  );
}
import type { S } from "./use-analysis";
function DemoDashboard({
  id,
  items,
  view,
}: {
  id: string;
  items: S["Summary"][];
  view: AnalysisView;
}) {
  const detail = useDetail(id);
  return detail.error ? (
    <Failure error={detail.error} retry={() => void detail.refetch()} />
  ) : detail.data ? (
    <Dashboard demo d={detail.data} items={items} view={view} />
  ) : (
    <Loading />
  );
}
