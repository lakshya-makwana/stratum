"use client";

import { useState } from "react";
import {
  ChartLine,
  FileDown,
  Scale,
  ShieldCheck,
  ChartSpline,
  SlidersHorizontal,
  ScanSearch,
  ChartColumnDecreasing,
  Database,
  Layers2,
  LogOut,
  Menu,
  PanelLeftClose,
} from "lucide-react";
import { Button } from "./ui/button";
import { ThemeToggle } from "./theme-toggle";
import { useLogout } from "@/features/auth/use-auth";

const sections = {
  reports: { label: "Reports", icon: FileDown },
  optimization: { label: "Optimization", icon: Scale },
  risk: { label: "Risk", icon: ShieldCheck },
  overview: { label: "Overview", icon: ChartLine },
  diagnosis: { label: "Diagnosis", icon: ChartColumnDecreasing },
  forecast: { label: "Forecast", icon: ChartSpline },
  anomalies: { label: "Anomalies", icon: ScanSearch },
};
export type AnalysisView = keyof typeof sections | "scenarios";
export function AppShell({
  demo = false,
  dataset,
  view,
  children,
  theme,
  email,
  workspace,
}: {
  demo?: boolean;
  dataset?: string;
  view?: AnalysisView;
  children: React.ReactNode;
  theme: string;
  email?: string;
  workspace?: string;
}) {
  const [expanded, setExpanded] = useState(false);
  const prefix = demo ? "/demo/" : "/datasets/";
  const logout = useLogout();
  return (
    <div className="app-shell">
      <aside
        className={`sidebar ${expanded ? "sidebar-expanded" : ""}`}
        id="workspace-nav"
      >
        <div className="sidebar-brand">
          <span className="brand">
            <Layers2 size={23} />
            stratum<span className="brand-dot">.</span>
          </span>
          <Button
            className="sidebar-close"
            variant="ghost"
            aria-label="Close navigation"
            onClick={() => setExpanded(false)}
          >
            <PanelLeftClose size={18} />
          </Button>
        </div>
        <div className="workspace-label">
          <span className="workspace-avatar">W</span>
          <div>
            <strong>{workspace ?? "Workspace"}</strong>
            <span>{demo ? "Read-only demo" : "Private workspace"}</span>
          </div>
        </div>
        <nav aria-label="Workspace">
          <p className="nav-heading">DATA</p>
          <a
            className={view ? "nav-link" : "nav-link active"}
            href={demo ? "/demo" : "/datasets"}
            aria-current={view ? undefined : "page"}
          >
            <Database size={17} />
            {demo ? "Demo home" : "Data centre"}
          </a>
          {dataset && (
            <>
              <p className="nav-heading analysis-nav">ANALYSIS</p>
              {Object.entries(sections)
                .filter(
                  ([key]) => !["optimization", "risk", "reports"].includes(key),
                )
                .map(([key, { label, icon: Icon }]) => (
                  <a
                    key={key}
                    className={view === key ? "nav-link active" : "nav-link"}
                    aria-current={view === key ? "page" : undefined}
                    href={prefix + encodeURIComponent(dataset) + "/" + key}
                  >
                    <Icon size={17} />
                    {label}
                  </a>
                ))}
              <p className="nav-heading analysis-nav">DECISIONS</p>
              <a
                className={
                  view === "scenarios" ? "nav-link active" : "nav-link"
                }
                aria-current={view === "scenarios" ? "page" : undefined}
                href={prefix + encodeURIComponent(dataset) + "/scenarios"}
              >
                <SlidersHorizontal size={17} />
                Scenario Lab
              </a>
              {Object.entries(sections)
                .filter(([key]) =>
                  ["optimization", "risk", "reports"].includes(key),
                )
                .map(([key, { label, icon: Icon }]) => (
                  <a
                    key={key}
                    className={view === key ? "nav-link active" : "nav-link"}
                    aria-current={view === key ? "page" : undefined}
                    href={prefix + encodeURIComponent(dataset) + "/" + key}
                  >
                    <Icon size={17} />
                    {label}
                  </a>
                ))}
            </>
          )}
        </nav>
        <div className="sidebar-bottom">
          <ThemeToggle initialTheme={theme} />
          {demo ? (
            <a className="nav-link" href="/login">
              Sign in
            </a>
          ) : (
            <>
              {" "}
              <div className="account">
                <span className="account-avatar">
                  {email?.charAt(0).toUpperCase() ?? "—"}
                </span>
                <span>{email ?? "Loading account…"}</span>
              </div>
              <Button
                variant="ghost"
                onClick={() => logout.mutate()}
                disabled={logout.isPending}
              >
                <LogOut size={16} />
                {logout.isPending ? "Signing out…" : "Sign out"}
              </Button>
              {logout.isError && (
                <p role="alert" className="field-error">
                  {logout.error.message}
                </p>
              )}
            </>
          )}
        </div>
      </aside>
      <div className="workspace-content">
        <header className="workspace-header">
          <div className="header-crumb">
            <Button
              className="mobile-menu"
              variant="ghost"
              aria-label="Open navigation"
              aria-expanded={expanded}
              aria-controls="workspace-nav"
              onClick={() => setExpanded(!expanded)}
            >
              <Menu size={18} />
            </Button>
            <span>Workspace</span>
            <span className="crumb-divider">/</span>
            <strong>
              {view === "scenarios"
                ? "Scenario Lab"
                : view
                  ? sections[view].label
                  : "Data centre"}
            </strong>
          </div>
          <span className="private-label">
            {demo ? "Read-only demo" : "Private workspace"}
          </span>
        </header>
        {children}
        <footer className="workspace-footer">
          <span>STRATUM</span>
          <span>Transparent by design.</span>
        </footer>
      </div>
    </div>
  );
}
