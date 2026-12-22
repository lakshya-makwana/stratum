import { it, expect } from "vitest";
import { money, dateLabel } from "./format";
it("retains paise and Indian grouping in full amounts", () => {
  expect(money(12345678.95)).toBe("₹1,23,45,678.95");
  expect(money(null)).toBe("—");
  expect(money(0)).toBe("₹0");
  expect(money(15, "GBP")).toBe("£15.00");
});
it("uses lakh and crore on compact axes", () => {
  expect(money(1860000, "INR", true)).toBe("₹18.6 L");
  expect(money(-24000000, "INR", true)).toBe("−₹2.4 Cr");
  expect(dateLabel("2026-12-05")).toBe("5 Dec 2026");
});
