import { useEffect, useState } from "react";
import {
  keepPreviousData,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import { request } from "@/lib/api-client";
import type { S } from "@/features/analysis/use-analysis";
import { assumptions, inputs, type Inputs } from "./inputs";

export function usePreview(dataset: S["Detail"], values: Inputs) {
  const parsed = inputs.safeParse(values);
  const body = parsed.success
    ? assumptions(parsed.data, Object.keys(dataset.categories))
    : null;
  const serialized = JSON.stringify(body);
  const [sent, setSent] = useState(serialized);
  useEffect(() => {
    const timer = window.setTimeout(() => setSent(serialized), 300);
    return () => window.clearTimeout(timer);
  }, [serialized]);
  const query = useQuery({
    queryKey: ["scenario-preview", dataset.id, sent],
    queryFn: () =>
      request(
        "/api/v1/datasets/" + dataset.id + "/scenarios/simulate",
        "POST",
        JSON.parse(sent),
      ) as Promise<S["ScenarioResult"]>,
    enabled: sent !== "null",
    placeholderData: keepPreviousData,
    gcTime: 30000,
  });
  const pending = sent !== serialized || query.isFetching;
  return {
    body,
    query,
    pending,
    valid: !!body && !pending && !!query.data && !query.error,
  };
}

export function useSaved(id: string) {
  const client = useQueryClient();
  const [offset, setOffset] = useState(0);
  const key = ["saved-scenarios", id];
  const url = "/api/v1/datasets/" + id + "/scenarios";
  const list = useQuery({
    queryKey: [...key, offset],
    queryFn: () =>
      request(url + "?limit=10&offset=" + offset, "GET") as Promise<
        S["SavedList"]
      >,
  });
  const save = useMutation({
    mutationFn: (values: S["SaveScenario"]) =>
      request(url, "POST", values) as Promise<S["SavedScenario"]>,
    onSuccess: () => {
      setOffset(0);
      return client.invalidateQueries({ queryKey: key });
    },
  });
  const remove = useMutation({
    mutationFn: (scenario: string) => request(url + "/" + scenario, "DELETE"),
    onSuccess: () => {
      if (list.data?.items.length === 1 && offset) setOffset(offset - 10);
      return client.invalidateQueries({ queryKey: key });
    },
  });
  return { list, save, remove, offset, setOffset };
}
