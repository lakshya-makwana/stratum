"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { apiPost } from "@/lib/api-client";
import type { Credentials } from "./schema";

export function useAuth(mode: "login" | "register") {
  const router = useRouter();
  const client = useQueryClient();
  return useMutation({
    mutationFn: (credentials: Credentials) =>
      apiPost(`/api/v1/auth/${mode}`, credentials),
    onSuccess: () => {
      client.clear();
      router.replace("/datasets");
      router.refresh();
    },
  });
}

export function useLogout() {
  const router = useRouter();
  const client = useQueryClient();
  return useMutation({
    mutationFn: () => apiPost("/api/v1/auth/logout"),
    onSuccess: () => {
      client.clear();
      router.replace("/login");
      router.refresh();
    },
  });
}
