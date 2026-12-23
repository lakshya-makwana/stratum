import { afterEach, describe, expect, it, vi } from "vitest";
import { apiGet, ApiError } from "./api-client";

afterEach(() => vi.unstubAllGlobals());
describe("API client", () => {
  it("refreshes an expired session and retries once", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce(new Response("{}", { status: 401 }))
      .mockResolvedValueOnce(new Response("{}"))
      .mockResolvedValueOnce(new Response(JSON.stringify({ items: [] })));
    vi.stubGlobal("fetch", fetcher);
    await expect(apiGet("/api/v1/datasets")).resolves.toEqual({ items: [] });
    expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
      "/api/v1/datasets",
      "/api/v1/auth/refresh",
      "/api/v1/datasets",
    ]);
  });
  it("preserves the server error message", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            error: { code: "unavailable", message: "Please retry later." },
          }),
          { status: 503 },
        ),
      ),
    );
    await expect(apiGet("/api/v1/datasets")).rejects.toMatchObject({
      status: 503,
      message: "Please retry later.",
    });
  });
  it("reports network failure without exposing an exception", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("private network details")),
    );
    await expect(apiGet("/api/v1/datasets")).rejects.toBeInstanceOf(ApiError);
  });
});
