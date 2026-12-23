import type { paths } from "./api-types";

type GetPath = {
  [P in keyof paths]: paths[P] extends { get: object } ? P : never;
}[keyof paths];
type PostPath = {
  [P in keyof paths]: paths[P] extends { post: object } ? P : never;
}[keyof paths];
type JsonResponse<T> = T extends { responses: infer R }
  ? {
      [S in keyof R]: S extends 200 | 201
        ? R[S] extends { content: { "application/json": infer V } }
          ? V
          : never
        : never;
    }[keyof R]
  : never;
type JsonBody<T> = T extends {
  requestBody: { content: { "application/json": infer V } };
}
  ? V
  : undefined;

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
  ) {
    super(message);
  }
}

let refreshRequest: Promise<unknown> | undefined;

async function refreshSession() {
  refreshRequest ??= request(
    "/api/v1/auth/refresh",
    "POST",
    undefined,
    false,
  ).finally(() => {
    refreshRequest = undefined;
  });
  return refreshRequest;
}

export async function request(
  path: string,
  method: string,
  body?: unknown,
  retry = true,
): Promise<unknown> {
  let response: Response;
  try {
    const demo =
      typeof window !== "undefined" &&
      /^\/demo(\/|$)/.test(window.location.pathname);
    const endpoint = demo
      ? path.replace(/^\/api\/v1\/datasets\//, "/api/v1/demo/datasets/")
      : path;
    response = await fetch(endpoint, {
      method,
      credentials: "same-origin",
      headers:
        body instanceof FormData ? {} : { "Content-Type": "application/json" },
      ...(body === undefined
        ? {}
        : { body: body instanceof FormData ? body : JSON.stringify(body) }),
    });
  } catch {
    throw new ApiError(
      0,
      "network_error",
      "Could not reach Stratum. Check your connection and try again.",
    );
  }
  if (response.status === 401 && retry && !path.includes("/auth/")) {
    await refreshSession();
    return request(path, method, body, false);
  }
  if (!response.ok) {
    const data: unknown = await response.json().catch(() => null);
    if (typeof data === "object" && data !== null && "error" in data) {
      const error = data.error;
      if (
        typeof error === "object" &&
        error !== null &&
        "message" in error &&
        "code" in error
      ) {
        throw new ApiError(
          response.status,
          String(error.code),
          String(error.message),
        );
      }
    }
    throw new ApiError(
      response.status,
      "request_failed",
      "The request failed. Try again.",
    );
  }
  return response.status === 204 ? undefined : response.json();
}

export async function apiGet<P extends GetPath>(
  path: P,
): Promise<JsonResponse<paths[P]["get"]>> {
  return request(path, "GET") as Promise<JsonResponse<paths[P]["get"]>>;
}

export async function apiPost<P extends PostPath>(
  path: P,
  body?: JsonBody<paths[P]["post"]>,
): Promise<JsonResponse<paths[P]["post"]>> {
  return request(path, "POST", body) as Promise<JsonResponse<paths[P]["post"]>>;
}
