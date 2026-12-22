import "@/styles/planning.css";
import { cookies } from "next/headers";
import { AnalysisPage } from "@/features/analysis/page";
export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return (
    <AnalysisPage
      id={id}
      view="optimization"
      theme={(await cookies()).get("stratum_theme")?.value ?? "system"}
    />
  );
}
