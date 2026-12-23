import { expect, test } from "@playwright/test";

test("register, change theme, reload, sign out and sign in", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const email = `smoke-${Date.now()}@example.com`;
  const password = "a-long-smoke-test-password";
  await page.goto("/register");
  await expect(
    page.getByRole("heading", { name: "Create an account" }),
  ).toBeVisible();
  await page.screenshot({
    path: "test-results/register-light.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Toggle colour theme" }).click();
  await page.screenshot({
    path: "test-results/register-dark.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Toggle colour theme" }).click();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page
    .getByRole("button", { name: "Create account", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "No datasets yet" }),
  ).toBeVisible();
  await expect(page.getByText(email, { exact: true })).toBeVisible();
  await page.screenshot({
    path: "test-results/datasets-light.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Toggle colour theme" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(
    page.getByRole("heading", { name: "No datasets yet" }),
  ).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.screenshot({
    path: "test-results/datasets-dark.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Sign out", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.screenshot({
    path: "test-results/login-dark.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Toggle colour theme" }).click();
  await page.screenshot({
    path: "test-results/login-light.png",
    fullPage: true,
  });
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "No datasets yet" }),
  ).toBeVisible();
  await page.context().clearCookies();
  await page.goto("/datasets");
  await expect(page).toHaveURL(/\/login$/);
  expect(errors).toEqual([]);
});

test("tablet sign-in layout and input validation", async ({ page }) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.goto("/login");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByText("Enter a valid email address.")).toBeVisible();
  await expect(page.getByText("Use at least 12 characters.")).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(overflow).toBe(false);
  await page.screenshot({
    path: "test-results/login-tablet.png",
    fullPage: true,
  });
});
