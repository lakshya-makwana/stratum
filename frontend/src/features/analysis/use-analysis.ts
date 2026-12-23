import { useQuery } from "@tanstack/react-query";
import { request } from "@/lib/api-client";
import type { components } from "@/lib/api-types";
export type S = components["schemas"];
type Resources = {
  forecast: S["Forecast"];
  anomalies: S["Anomalies"];
  overview: S["Overview"];
  "diagnosis/pareto": S["Pareto"];
  "diagnosis/variance": S["Variance"];
  "cost-control": S["Control"];
};
export function useAnalysis<P extends keyof Resources>(
  id: string,
  section: P,
  params: Record<string, string>,
  enabled = true,
) {
  const url =
    "/api/v1/datasets/" +
    encodeURIComponent(id) +
    "/" +
    section +
    "?" +
    new URLSearchParams(params);
  return useQuery({
    queryKey: ["analysis", url],
    enabled,
    queryFn: () => request(url, "GET") as Promise<Resources[P]>,
  });
}
export function useDetail(id: string) {
  return useQuery({
    queryKey: ["dataset", id],
    queryFn: () =>
      request("/api/v1/datasets/" + encodeURIComponent(id), "GET") as Promise<
        S["Detail"]
      >,
  });
}
