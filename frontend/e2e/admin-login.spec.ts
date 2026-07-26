import { expect, test } from "@playwright/test";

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

test.describe("admin browser smoke", () => {
  test("renders login form without demo credential helpers by default", async ({ page }) => {
    await page.goto("/admin/login");

    await expect(page.getByText("RestaurantAI")).toBeVisible();
    await expect(page.getByRole("heading", { name: "Welcome back." })).toBeVisible();
    await expect(page.getByPlaceholder("Email")).toBeVisible();
    await expect(page.getByPlaceholder("Password")).toBeVisible();
    await expect(page.getByText("Local demo accounts")).toHaveCount(0);
  });

  test("shows login API errors", async ({ page }) => {
    await page.route("**/api/auth/login", async (route) => {
      await route.fulfill({
        status: 401,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Invalid email or password" }),
      });
    });

    await page.goto("/admin/login");
    await page.getByPlaceholder("Email").fill("owner@restaurantai.com");
    await page.getByPlaceholder("Password").fill("wrong-password");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page.getByText("Invalid email or password")).toBeVisible();
  });

  test("logs in with mocked API responses and reaches dashboard empty state", async ({ page }) => {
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

    await page.goto("/admin/login");
    await page.getByPlaceholder("Email").fill("owner@restaurantai.com");
    await page.getByPlaceholder("Password").fill("owner12345");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/\/admin\/dashboard$/);
    await expect(page.getByText("No restaurant assigned")).toBeVisible();
    await expect(page.getByText("A platform admin needs to assign a restaurant")).toBeVisible();
  });
});
