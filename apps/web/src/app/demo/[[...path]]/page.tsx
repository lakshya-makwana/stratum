import "@/styles/scenarios.css";
import "@/styles/planning.css";
import { cookies } from "next/headers";
import { notFound } from "next/navigation";
import { Demo } from "@/features/analysis/demo";
const views = [
  "overview",
  "diagnosis",
  "forecast",
  "anomalies",
  "scenarios",
  "risk",
  "optimization",
  "reports",
] as const;
export default async function Page({
  params,
}: {
  params: Promise<{ path?: string[] }>;
}) {
  const { path = [] } = await params;
  const view = views.find((v) => v === (path[1] ?? "overview"));
  if (!view || path.length > 2) notFound();
  return (
    <Demo
      id={path[0]}
      view={view}
      theme={(await cookies()).get("stratum_theme")?.value ?? "system"}
    />
  );
}
