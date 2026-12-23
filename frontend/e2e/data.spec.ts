import { test, expect } from "@playwright/test";
test("review, import, persist and generate", async ({ page }) => {
  await page.goto("/register");
  await page
    .getByLabel("Email address")
    .fill("data" + Date.now() + "@example.com");
  await page
    .getByLabel("Password", { exact: true })
    .fill("synthetic-test-password");
  await page.getByText("Create account", { exact: true }).click();
  await page.getByLabel("Choose file").setInputFiles({
    name: "test.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("Date,Cost,Item\n2024-01-01,50,Tile\nbad,-5,Tile"),
  });
  await page.getByText("Map columns").click();
  await page.getByText("Review quality").click();
  await expect(page.getByText("1 accepted · 1 rejected")).toBeVisible();
  await page.getByText("Import 1 rows").click();
  await page.getByLabel("Tile").selectOption("fixed");
  await expect(page.getByLabel("Tile")).toHaveValue("fixed");
  await page.reload();
  await expect(page.getByLabel("Tile")).toHaveValue("fixed");
  await page.getByText("All datasets").click();
  await page.getByText("Generate synthetic data").click();
  await expect(page.getByText(/Includes planted/)).toBeVisible();
  await page.screenshot({ path: "test-results/synthetic.png", fullPage: true });
});
