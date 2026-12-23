import { test, expect, type Page, type Cookie } from "@playwright/test";
const headers = { Origin: "http://localhost:3000" };
// Each test has a separate browser context and dataset in one synthetic workspace.
let session: Cookie[];
test.beforeAll(async ({ request }) => {
  const response = await request.post("/api/v1/auth/register", {
    headers,
    data: {
      email: "scenario" + Date.now() + "@example.com",
      password: "synthetic-password",
    },
  });
  expect(response.status()).toBe(201);
  session = (await request.storageState()).cookies;
});
test.beforeEach(async ({ context }) => {
  await context.addCookies(session);
});
async function capture(page: Page) {
  await page.mouse.move(5, 5);
  await page.evaluate(() => document.fonts.ready);
  for (const colorScheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme });
    await page.screenshot({
      path: "test-results/scenarios-" + colorScheme + ".png",
      fullPage: true,
    });
  }
}

test("change assumptions, save three cases, reload, restore and delete", async ({
  page,
}) => {
  test.setTimeout(60000);
  const issues: string[] = [];
  page.on("pageerror", (e) => issues.push(e.message));
  page.on("console", (m) => {
    if (["warning", "error"].includes(m.type())) issues.push(m.text());
  });
  const response = await page.request.post("/api/v1/datasets/synthetic", {
    headers,
  });
  const { id } = await response.json();
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto("/datasets?dataset=" + id);
  await page.getByRole("link", { name: "Scenario Lab" }).click();
  const projected = page.getByRole("table", {
    name: "Baseline versus scenario",
  });
  await expect(projected).toBeVisible();
  const price = page.getByRole("spinbutton", { name: "Price (%)" });
  const position = () =>
    projected.evaluate((el) => el.getBoundingClientRect().top + window.scrollY);
  const original = await position();
  let calls = 0;
  page.on("request", (req) => {
    if (req.url().endsWith("/scenarios/simulate")) calls++;
  });
  await price.fill("5");
  await page.getByRole("spinbutton", { name: "Volume (%)" }).fill("-2");
  await page.getByRole("spinbutton", { name: "Labour (%)" }).fill("-4");
  await expect(page.getByRole("slider", { name: "Price slider" })).toHaveValue(
    "5",
  );
  await expect(page.locator(".lab-output")).toHaveAttribute(
    "aria-busy",
    "false",
  );
  expect(calls).toBe(1);
  expect(await position()).toBe(original);
  await expect(page.locator(".recharts-bar-rectangle").first()).toBeVisible();
  const saved = page.getByRole("table", { name: "Saved scenarios" });
  for (const [name, value] of [
    ["Price test", "5"],
    ["Expansion", "8"],
    ["Discount", "-3"],
  ]) {
    await price.fill(value);
    await page.getByRole("textbox", { name: "Scenario name" }).fill(name);
    await page.getByRole("button", { name: "Save scenario" }).click();
    await expect(saved.getByRole("columnheader", { name })).toBeVisible();
  }
  await page.reload();
  await expect(saved.locator("thead th")).toHaveCount(4);
  await page.getByRole("button", { name: "Load Price test" }).click();
  await expect(price).toHaveValue("5");
  await expect(page.locator(".lab-output")).toHaveAttribute(
    "aria-busy",
    "false",
  );
  await capture(page);
  await page
    .getByRole("button", { name: "Show table for Sensitivity" })
    .click();
  await expect(
    page
      .getByRole("table", { name: "Sensitivity" })
      .getByText("Price", { exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Delete Expansion" }).click();
  await page.getByRole("button", { name: "Confirm delete" }).click();
  await expect(saved.locator("thead th")).toHaveCount(3);
  await page.getByRole("button", { name: "Reset", exact: true }).click();
  await expect(price).toHaveValue("0");
  await page.getByRole("spinbutton", { name: "Horizon (days)" }).fill("30");
  await expect(page).toHaveURL(/days=30/);
  await page.reload();
  await expect(
    page.getByRole("spinbutton", { name: "Horizon (days)" }),
  ).toHaveValue("30");
  await page.setViewportSize({ width: 768, height: 1024 });
  await expect(projected).toBeVisible();
  await expect
    .poll(() =>
      page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    )
    .toBe(true);
  expect(issues).toEqual([]);
});

test("cost-only datasets hide sales assumptions and calculate cost changes", async ({
  page,
}) => {
  const response = await page.request.post("/api/v1/datasets", {
    headers,
    multipart: {
      name: "costs",
      mapping: JSON.stringify({
        occurred_on: "Date",
        amount: "Cost",
        category: "Group",
      }),
      file: {
        name: "costs.csv",
        mimeType: "text/csv",
        buffer: Buffer.from("Date,Cost,Group\n2025-01-01,10,Fuel"),
      },
    },
  });
  const { id } = await response.json();
  await page.goto("/datasets/" + id + "/scenarios");
  await expect(page.getByText(/Cost-only mode/)).toBeVisible();
  await expect(page.getByRole("slider", { name: /Price|Volume/ })).toHaveCount(
    0,
  );
  await page.getByRole("spinbutton", { name: "Fuel (%)" }).fill("10");
  await expect(page.locator(".headline-result strong")).toHaveText("₹4,015");
  await page
    .getByRole("spinbutton", { name: "Fixed cost change (INR)" })
    .fill("-10");
  await expect(page.locator("main").getByRole("alert")).toContainText(
    "cannot be negative",
  );
  await page.getByRole("button", { name: "Reset", exact: true }).click();
  await expect(page.locator(".headline-result strong")).toHaveText("₹3,650");
});

test("compare feasible plans and simulate costs", async ({ page }) => {
  test.setTimeout(90000);
  const { id } = await (
    await page.request.post("/api/v1/datasets/synthetic?seed=77", { headers })
  ).json();
  await page.goto("/datasets/" + id + "/optimization");
  await page.getByRole("button", { name: "Optimize plan" }).click();
  await expect(page.getByText("Modeled return")).toBeVisible();
  for (const view of ["optimization", "workforce", "risk"]) {
    if (view === "workforce") {
      await page.getByRole("button", { name: "Workforce" }).click();
      await expect(page.getByText("Daily wage cost")).toBeVisible();
    }
    if (view === "risk") {
      await page.getByRole("link", { name: "Risk", exact: true }).click();
      await page.getByLabel("Budget (₹, optional)").fill("500000");
      await page.getByRole("button", { name: "Run simulation" }).click();
      await expect(page.getByText(/Probability of loss/)).toBeVisible();
    }
    for (const colorScheme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme });
      await page.screenshot({
        path: "test-results/" + view + "-" + colorScheme + ".png",
        fullPage: true,
      });
    }
  }
});
