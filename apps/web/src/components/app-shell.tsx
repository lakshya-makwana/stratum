"use client";

import { useState } from "react";
import { Database, Layers2, LogOut, Menu, PanelLeftClose } from "lucide-react";
import { Button } from "./ui/button";
import { ThemeToggle } from "./theme-toggle";
import { useLogout } from "@/features/auth/use-auth";

export function AppShell({
  children,
  theme,
  email,
  workspace,
}: {
  children: React.ReactNode;
  theme: string;
  email?: string;
  workspace?: string;
}) {
  const [expanded, setExpanded] = useState(false);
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
            <span>Private workspace</span>
          </div>
        </div>
        <nav aria-label="Workspace">
          <p className="nav-heading">DATA</p>
          <a className="nav-link active" href="/datasets" aria-current="page">
            <Database size={17} />
            Data centre
          </a>
        </nav>
        <div className="sidebar-bottom">
          <ThemeToggle initialTheme={theme} />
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
            <strong>Data centre</strong>
          </div>
          <span className="private-label">Private workspace</span>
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
