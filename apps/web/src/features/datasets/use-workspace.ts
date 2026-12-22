"use client";

import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api-client";

export function useWorkspace() {
  return useQuery({
    queryKey: ["workspace"],
    queryFn: () => apiGet("/api/v1/workspace"),
  });
}

export function useDatasets() {
  return useQuery({
    queryKey: ["datasets"],
    queryFn: () => apiGet("/api/v1/datasets"),
  });
}
