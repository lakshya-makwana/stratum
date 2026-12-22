import { test, expect, type Page } from "@playwright/test";

async function capture(page: Page, name: string) {
  await page.evaluate(() => document.fonts.ready);
  for (const theme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: theme });
    const line = page.locator(".recharts-line-curve");
    await expect(line).toBeVisible();
    expect(await line.evaluate((el) => getComputedStyle(el).stroke)).not.toBe(
      "none",
    );
    const tick = page.locator(".chart-view svg tspan").first();
    await expect(tick).toBeVisible();
    const labelColor = await page
      .locator(".chart-view p")
      .first()
      .evaluate((el) => getComputedStyle(el).color);
    await expect(tick).toHaveCSS("fill", labelColor);
    await page.screenshot({
      path: "test-results/" + name + "-" + theme + ".png",
      fullPage: true,
    });
  }
}
test("explore generated costs, share the period and inspect projections", async ({
  page,
}) => {
  test.setTimeout(60000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (["warning", "error"].includes(m.type())) errors.push(m.text());
  });
  await page.setViewportSize({ width: 1440, height: 980 });
  const headers = { Origin: "http://localhost:3000" };
  const account = await page.request.post("/api/v1/auth/register", {
    headers,
    data: {
      email: "charts" + Date.now() + "@example.com",
      password: "synthetic-password",
    },
  });
  expect(account.status()).toBe(201);
  const generated = await page.request.post("/api/v1/datasets/synthetic", {
    headers,
  });
  expect(generated.ok()).toBeTruthy();
  const { id } = await generated.json();
  await page.goto("/datasets?dataset=" + id);
  await page.getByRole("link", { name: "Overview" }).click();
  await expect(page.locator(".recharts-area-curve")).toBeVisible();
  await capture(page, "overview");
  await page.getByLabel("Period start").fill("2025-03-01");
  await page.getByLabel("Interval").selectOption("weekly");
  await page.getByRole("button", { name: "Apply" }).click();
  await expect(page).toHaveURL(/freq=weekly/);
  await expect(page.getByText(/Changes versus/)).toBeVisible();
  await page.reload();
  await page
    .getByRole("button", { name: "Show table for Financial trend" })
    .click();
  await expect(
    page.getByRole("table").getByText("1 Mar 2025", { exact: true }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Diagnosis" }).click();
  await expect(page.getByText("overrun", { exact: true })).toHaveCount(2);
  await expect(
    page.getByRole("heading", { name: "Profit change" }),
  ).toBeVisible();
  await expect(page.locator(".recharts-line-curve")).toBeVisible();
  await capture(page, "diagnosis");
  await expect(page.getByText("at risk", { exact: true })).toHaveCount(0);
  await page.getByLabel("Group by").selectOption("entity");
  await page.getByRole("button", { name: "Apply" }).click();
  await page
    .getByRole("button", { name: "Show table for Cost change by entity" })
    .click();
  await expect(
    page
      .getByRole("table", { name: "Cost change by entity" })
      .getByText("Site 1"),
  ).toBeVisible();
  await page.setViewportSize({ width: 768, height: 1024 });
  await expect
    .poll(() =>
      page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    )
    .toBe(true);
  expect(errors).toEqual([]);
});
test("cost-only import explains unavailable analysis", async ({ page }) => {
  const headers = { Origin: "http://localhost:3000" };
  await page.request.post("/api/v1/auth/register", {
    headers,
    data: {
      email: "limits" + Date.now() + "@example.com",
      password: "synthetic-password",
    },
  });
  const upload = await page.request.post("/api/v1/datasets", {
    headers,
    multipart: {
      file: {
        name: "test.csv",
        mimeType: "text/csv",
        buffer: Buffer.from(
          "Date,Cost\\n2025-01-01,20\\n2025-02-01,30".replaceAll("\\n", "\n"),
        ),
      },
      name: "Test",
      mapping: JSON.stringify({ occurred_on: "Date", amount: "Cost" }),
    },
  });
  const { id } = await upload.json();
  await page.goto("/datasets/" + id + "/overview");
  await expect(page.getByText(/Add revenue records/)).toBeVisible();
  await page.getByRole("link", { name: "Diagnosis" }).click();
  await expect(page.getByText(/Cost control needs/)).toBeVisible();
  await expect(page.getByText(/Add revenue records/)).toBeVisible();
});
