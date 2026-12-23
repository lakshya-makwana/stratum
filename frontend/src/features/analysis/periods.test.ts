import { expect, it } from "vitest";
import { defaults } from "./periods";
it("compares equal inclusive windows across leap day", () => {
  expect(defaults("2024-02-26", "2024-03-01")).toEqual({
    start_a: "2024-02-27",
    end_a: "2024-02-28",
    start: "2024-02-29",
    end: "2024-03-01",
  });
});
