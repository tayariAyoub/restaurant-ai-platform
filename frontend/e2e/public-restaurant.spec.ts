import { expect, test } from "@playwright/test";

test.describe("public restaurant browser smoke", () => {
  test("renders the Bella Napoli homepage and menu route", async ({ page }) => {
    await page.goto("/restaurants/bella-napoli");

    await expect(page.getByRole("heading", { name: "Bella Napoli" }).first()).toBeVisible();
    await expect(page.getByRole("link", { name: /Speisekarte/ }).first()).toBeVisible();
    await expect(page.getByRole("link", { name: /Reservierungen/ }).first()).toBeVisible();

    await page.getByRole("link", { name: /Speisekarte/ }).first().click();

    await expect(page).toHaveURL(/\/restaurants\/bella-napoli\/menu$/);
    await expect(page.getByRole("heading", { name: /Speisekarte|menu/i }).first()).toBeVisible();
    await expect(page.getByText(/Margherita|Burrata Pugliese/).first()).toBeVisible();
  });

  test("renders legal routes used by public footer links", async ({ page }) => {
    await page.goto("/impressum");
    await expect(page.getByRole("heading", { name: /Impressum/i })).toBeVisible();
    await expect(page.getByText(/Angaben m.*ssen/i).first()).toBeVisible();

    await page.goto("/datenschutz");
    await expect(page.getByRole("heading", { name: /Datenschutz/i })).toBeVisible();
    await expect(page.getByText(/KI-Assistent|Chat-Hinweis/i).first()).toBeVisible();
  });

  test("shows the mobile quick-action bar on a phone viewport", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/restaurants/bella-napoli");

    const quickActions = page.getByRole("navigation", { name: "Mobile Schnellaktionen" });
    await expect(quickActions).toBeVisible();
    await expect(quickActions.getByRole("link", { name: /Speisekarte/ })).toBeVisible();
    await expect(quickActions.getByRole("link", { name: /Tisch reservieren/ })).toBeVisible();
    await expect(quickActions.getByRole("link", { name: /Restaurant anrufen/ })).toBeVisible();
  });
});
