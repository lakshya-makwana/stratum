import { cookies } from "next/headers";
import { DatasetsPage } from "@/features/datasets/datasets-page";

export default async function Datasets() {
  return (
    <DatasetsPage
      theme={(await cookies()).get("stratum_theme")?.value ?? "system"}
    />
  );
}
