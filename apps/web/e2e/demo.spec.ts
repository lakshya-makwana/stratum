import { test, expect } from "@playwright/test";
test("explore the read-only demo and download selected sections", async ({
  page,
}) => {
  test.setTimeout(120000);
  await page.setViewportSize({ width: 1440, height: 980 });
  await page.goto("/demo");
  await expect(
    page.getByRole("heading", { name: /cost by category/i }),
  ).toBeVisible();
  const capture = async (name: string) => {
    for (const colorScheme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme });
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({
        path: "test-results/demo-" + name + "-" + colorScheme + ".png",
      });
    }
  };
  await capture("overview");
  const open = async (name: string) => {
    await page.getByRole("link", { name, exact: true }).click();
    await expect(
      page.getByText(/Read-only demo · Site operations/),
    ).toBeVisible();
  };
  await open("Diagnosis");
  await expect(
    page.getByRole("heading", { name: "Findings" }).first(),
  ).toBeVisible();
  await open("Forecast");
  await expect(
    page.getByRole("table", { name: "Model comparison" }),
  ).toBeVisible();
  await open("Scenario Lab");
  await page.getByRole("spinbutton", { name: "Price (%)" }).fill("5");
  await expect(page.locator(".lab-output table").first()).toBeVisible();
  await expect(page.getByText("Save scenario")).toHaveCount(0);
  await open("Risk");
  await page.getByRole("button", { name: "Run simulation" }).click();
  await expect(page.getByText(/Probability of loss/)).toBeVisible();
  await open("Reports");
  await expect(
    page.getByRole("heading", { name: "Limitations" }),
  ).toBeVisible();
  await page.getByRole("checkbox", { name: "Anomalies" }).uncheck();
  await expect(page.getByRole("heading", { name: "Anomalies" })).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Limitations" }),
  ).toBeVisible();
  await capture("reports");
  for (const [label, extension] of [
    ["PDF", "pdf"],
    ["Excel", "xlsx"],
  ]) {
    const wait = page.waitForEvent("download");
    await page.getByRole("link", { name: "Download " + label }).click();
    const file = await wait;
    expect(file.suggestedFilename()).toBe("stratum." + extension);
    expect(await file.failure()).toBeNull();
  }
});
