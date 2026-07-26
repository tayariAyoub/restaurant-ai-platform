import { expect, test, type Page } from "@playwright/test";

const ownerUser = {
  id: 1,
  email: "owner@restaurantai.com",
  name: "Demo Owner",
  role: "RESTAURANT_OWNER",
  restaurant_id: 1,
  is_active: true,
};

const dashboardStats = {
  restaurants: 0,
  owners: 1,
  reservations: 0,
  conversations: 0,
  unanswered: 0,
  new_orders: 0,
  notification_health: {
    enabled: false,
    status: "missing_config",
    missing_config: ["SMTP_HOST", "SMTP_FROM_EMAIL", "NOTIFICATION_TO_EMAIL"],
    message: "Email alerts are not configured.",
  },
};

test.describe("production Content Security Policy", () => {
  test("is sent on the public restaurant page without CSP violations", async ({ page }) => {
    const violations = watchCspViolations(page);
    const csp = await gotoAndExpectCsp(page, "/restaurants/bella-napoli");

    expect(csp).toContain("default-src 'self'");
    expect(csp).toContain("script-src 'self' 'unsafe-inline'");
    expect(csp).toContain("img-src 'self' data: blob: https://images.unsplash.com");
    expect(csp).not.toContain("*");
    expect(csp).not.toContain("'unsafe-eval'");
    await expect(page.getByRole("heading", { name: "Bella Napoli" }).first()).toBeVisible();

    await page.getByRole("link", { name: /Speisekarte/ }).first().click();
    await expect(page).toHaveURL(/\/restaurants\/bella-napoli\/menu$/);
    expect(violations).toEqual([]);
  });

  test("allows the Wise & Ayo theme's current font and image sources", async ({ page }) => {
    const violations = watchCspViolations(page);
    const csp = await gotoAndExpectCsp(page, "/restaurants/wise-and-ayo");

    expect(csp).toContain("style-src 'self' 'unsafe-inline' https://fonts.googleapis.com");
    expect(csp).toContain("font-src 'self' data: https://fonts.gstatic.com");
    await expect(page.locator(".wise-ayo-theme")).toBeVisible();
    await expect(page.getByRole("heading", { name: /Wise & Ayo/i }).first()).toBeVisible();
    expect(violations).toEqual([]);
  });

  test("is sent on admin pages without breaking mocked login flow", async ({ page }) => {
    const violations = watchCspViolations(page);

    await page.route("**/api/auth/login", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({ access_token: "browser-smoke-token", token_type: "bearer" }),
      });
    });
    await page.route("**/api/auth/me", async (route) => {
      await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(ownerUser) });
    });
    await page.route("**/api/admin/dashboard", async (route) => {
      await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(dashboardStats) });
    });
    await page.route("**/api/admin/restaurants-overview", async (route) => {
      await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify([]) });
    });

    const csp = await gotoAndExpectCsp(page, "/admin/login");
    expect(csp).toContain("connect-src 'self'");

    await page.getByPlaceholder("Email").fill("owner@restaurantai.com");
    await page.getByPlaceholder("Password").fill("owner12345");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/admin\/dashboard$/);
    await expect(page.getByText("No restaurant assigned")).toBeVisible();
    expect(violations).toEqual([]);
  });
});

async function gotoAndExpectCsp(page: Page, path: string) {
  const response = await page.goto(path);
  expect(response?.ok()).toBe(true);
  const csp = response?.headers()["content-security-policy"] || "";
  expect(csp).toBeTruthy();
  return csp;
}

function watchCspViolations(page: Page) {
  const violations: string[] = [];
  page.on("console", (message) => {
    const text = message.text();
    if (/content security policy|violates the following content security policy/i.test(text)) {
      violations.push(text);
    }
  });
  return violations;
}
