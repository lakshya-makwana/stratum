import { describe, expect, it } from "vitest";
import { credentialsSchema } from "./schema";

describe("account credentials", () => {
  it("rejects malformed emails and passwords outside API limits", () => {
    expect(
      credentialsSchema.safeParse({ email: "bad", password: "short" }).success,
    ).toBe(false);
    expect(
      credentialsSchema.safeParse({
        email: "a@example.com",
        password: "x".repeat(129),
      }).success,
    ).toBe(false);
    expect(
      credentialsSchema.safeParse({
        email: "a@example.com",
        password: "a-long-private-password",
      }).success,
    ).toBe(true);
  });
});
