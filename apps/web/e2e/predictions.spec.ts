import { test, expect, type Page } from "@playwright/test";

async function register(page: Page) {
  const response = await page.request.post("/api/v1/auth/register", {
    headers: { Origin: "http://localhost:3000" },
    data: {
      email: "predict" + Date.now() + "@example.com",
      password: "synthetic-password",
    },
  });
  expect(response.status()).toBe(201);
}
async function capture(page: Page, name: string) {
  await page.evaluate(() => document.fonts.ready);
  for (const colorScheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme });
    await page.screenshot({
      path: "test-results/" + name + "-" + colorScheme + ".png",
      fullPage: true,
    });
  }
}

test("forecast, compare windows and inspect ranked anomalies", async ({
  page,
}) => {
  test.setTimeout(60000);
  const issues: string[] = [];
  page.on("pageerror", (e) => issues.push(e.message));
  page.on("console", (m) => {
    if (["warning", "error"].includes(m.type())) issues.push(m.text());
  });
  await register(page);
  const response = await page.request.post("/api/v1/datasets/synthetic", {
    headers: { Origin: "http://localhost:3000" },
  });
  const { id } = await response.json();
  await page.setViewportSize({ width: 1440, height: 980 });
  await page.goto("/datasets?dataset=" + id);
  await page.getByRole("link", { name: "Forecast" }).click();
  await expect(
    page.getByRole("table", { name: "Model comparison" }).locator("tbody tr"),
  ).toHaveCount(5);
  await expect(page.locator(".recharts-area-area")).toBeVisible();
  await expect(page.locator(".recharts-line-curve")).toHaveCount(2);
  await capture(page, "forecast");
  await page
    .getByRole("combobox", { name: "Target" })
    .selectOption("category:Labour");
  await page.getByLabel("Horizon").selectOption("weekly-2");
  await page.getByRole("button", { name: "Run forecast" }).click();
  await expect(page).toHaveURL(/weekly-2/);
  await page.reload();
  await page
    .getByRole("button", { name: "Show table for Labour cost forecast" })
    .click();
  await expect(
    page.getByRole("columnheader", { name: "Week ending" }),
  ).toBeVisible();
  await page.getByText(/Validation windows for/).click();
  await expect(
    page.getByRole("table", { name: "Validation windows" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Anomalies" }).click();
  const flags = page.getByRole("table", { name: "Flagged records" });
  await expect(flags.locator("tbody tr")).toHaveCount(50);
  await capture(page, "anomalies");
  await page
    .getByRole("combobox", { name: "Detector" })
    .selectOption("robust_zscore");
  await expect(page).toHaveURL(/robust_zscore/);
  await expect(
    flags
      .getByText("Robust z-score", { exact: true })
      .filter({ visible: true }),
  ).toHaveCount(50);
  await flags.locator("summary").first().click();
  await expect(flags.getByText("Group median").first()).toBeVisible();
  await page.getByRole("link", { name: "Next" }).click();
  await expect(page.getByRole("link", { name: "Previous" })).toBeVisible();
  await page.setViewportSize({ width: 768, height: 1024 });
  await expect
    .poll(() =>
      page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    )
    .toBe(true);
  expect(issues).toEqual([]);
});

test("constant amounts keep the baseline and short histories explain requirements", async ({
  page,
}) => {
  await register(page);
  for (const days of [57, 2]) {
    const lines = Array.from(
      { length: days },
      (_, i) =>
        new Date(Date.UTC(2025, 0, i + 1)).toISOString().slice(0, 10) + ",10",
    );
    const response = await page.request.post("/api/v1/datasets", {
      headers: { Origin: "http://localhost:3000" },
      multipart: {
        name: "costs" + days,
        mapping: JSON.stringify({ occurred_on: "Date", amount: "Cost" }),
        file: {
          name: "costs.csv",
          mimeType: "text/csv",
          buffer: Buffer.from(["Date,Cost", ...lines].join("\n")),
        },
      },
    });
    const { id } = await response.json();
    await page.goto("/datasets/" + id + "/forecast");
    await expect(
      page.getByText(
        days === 57
          ? /No model improved on the naive baseline/
          : /56 days of history/,
      ),
    ).toBeVisible();
    if (days === 2) {
      await page.getByRole("link", { name: "Anomalies" }).click();
      await expect(page.getByText(/14 records in one entity/)).toBeVisible();
    }
  }
});
