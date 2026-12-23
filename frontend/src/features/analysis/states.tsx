import { Button } from "@/components/ui/button";
export function Loading() {
  return (
    <div
      className="analysis-loading"
      role="status"
      aria-label="Loading analysis"
    >
      <div className="skeleton skeleton-title" />
      <div className="skeleton" />
      <div className="skeleton" />
    </div>
  );
}
export function Failure({ error, retry }: { error: Error; retry: () => void }) {
  return (
    <div role="alert" className="notice">
      {error.message}{" "}
      <Button variant="outline" onClick={retry}>
        Retry
      </Button>
    </div>
  );
}
export function Missing({ children }: { children: React.ReactNode }) {
  return (
    <div className="notice">
      {children} <a href="/datasets">Open Data Centre</a>
    </div>
  );
}
