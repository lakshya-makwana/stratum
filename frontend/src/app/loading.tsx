export default function Loading() {
  return (
    <main className="loading-state" role="status" aria-label="Loading page">
      <div className="skeleton skeleton-title" />
      <div className="skeleton" />
      <div className="skeleton skeleton-short" />
    </main>
  );
}
