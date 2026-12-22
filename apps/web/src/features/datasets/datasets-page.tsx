"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Database, FolderOpen, LockKeyhole } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api-client";
import { useDatasets, useWorkspace } from "./use-workspace";

export function DatasetsPage({ theme }: { theme: string }) {
  const workspace = useWorkspace();
  const datasets = useDatasets();
  const router = useRouter();
  const error = workspace.error ?? datasets.error;
  const unauthorized = error instanceof ApiError && error.status === 401;
  useEffect(() => {
    if (unauthorized) router.replace("/login");
  }, [unauthorized, router]);
  return (
    <AppShell
      theme={theme}
      email={workspace.data?.email}
      workspace={workspace.data?.name}
    >
      <main id="main-content" className="datasets-main">
        <div className="page-heading">
          <div>
            <p className="eyebrow">YOUR DATA, IN ONE PLACE</p>
            <h1>Data centre</h1>
            <p className="muted">The foundation for every decision.</p>
          </div>
          <span className="section-icon">
            <Database size={22} />
          </span>
        </div>
        <div className="dataset-toolbar">
          <h2>Datasets</h2>
          <span className="count-badge">
            {datasets.data?.items.length ?? "—"}
          </span>
        </div>
        {workspace.isPending || datasets.isPending || unauthorized ? (
          <div
            className="loading-state"
            role="status"
            aria-label="Loading workspace"
          >
            <div className="skeleton skeleton-title" />
            <div className="skeleton" />
            <div className="skeleton skeleton-short" />
          </div>
        ) : error ? (
          <div className="data-error" role="alert">
            <h3>Could not load your workspace</h3>
            <p>{error.message}</p>
            <Button
              variant="outline"
              onClick={() => {
                void workspace.refetch();
                void datasets.refetch();
              }}
            >
              Try again
            </Button>
          </div>
        ) : (
          <section className="empty-state">
            <span className="empty-icon">
              <FolderOpen size={28} strokeWidth={1.5} />
            </span>
            <h3>No datasets yet</h3>
            <p>
              Your workspace is ready. Dataset upload and synthetic
              <br className="desktop-break" /> site operations data will be
              available in the Data Centre phase.
            </p>
            <span className="phase-label">Foundation · Phase 0</span>
          </section>
        )}
        <div className="data-footnote">
          <LockKeyhole size={14} />
          <p>
            Only you can access this workspace. No business data has been
            loaded.
          </p>
        </div>
      </main>
    </AppShell>
  );
}
