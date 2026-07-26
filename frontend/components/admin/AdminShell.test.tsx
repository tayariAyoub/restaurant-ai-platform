import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import AdminShell from "./AdminShell";
import { routerReplaceMock } from "@/test/setup";
import { renderWithUser } from "@/test/test-utils";
import type { RestaurantOverview, User } from "@/lib/types";

const adminRequestMock = vi.hoisted(() => vi.fn());

vi.mock("@/lib/api", () => ({
  adminRequest: adminRequestMock,
}));

const owner: User = {
  id: 7,
  email: "owner@example.com",
  name: "Owner Example",
  role: "RESTAURANT_OWNER",
  is_active: true,
  created_at: "2026-01-01T00:00:00Z",
};

const restaurantOverview: RestaurantOverview = {
  id: 1,
  owner_id: 7,
  theme_id: 1,
  name: "Bella Napoli",
  slug: "bella-napoli",
  city: "Berlin",
  email: "ciao@bella.example",
  hero_image: "",
  is_published: true,
  created_at: "2026-01-01T00:00:00Z",
  owner_name: "Owner Example",
  owner_email: "owner@example.com",
  theme_name: "Italian",
  menu_items: 3,
  image_count: 0,
  reservation_count: 0,
  new_reservations: 0,
  new_orders: 0,
  conversation_count: 0,
  unanswered_count: 0,
  setup_percent: 90,
  checklist: {
    information: true,
    opening_hours: true,
    branding: true,
    menu: true,
    design: true,
    chatbot: true,
  },
};

describe("AdminShell auth gate", () => {
  beforeEach(() => {
    vi.unstubAllEnvs();
    localStorage.clear();
    adminRequestMock.mockReset();
    routerReplaceMock.mockReset();
  });

  it("redirects to login without a token when cookie auth mode is disabled", async () => {
    renderWithUser(<AdminShell><div>Workspace</div></AdminShell>);

    await waitFor(() => {
      expect(routerReplaceMock).toHaveBeenCalledWith("/admin/login");
    });
    expect(adminRequestMock).not.toHaveBeenCalled();
  });

  it("loads the admin shell without a local token when cookie auth mode is enabled", async () => {
    vi.stubEnv("NEXT_PUBLIC_AUTH_COOKIE_ENABLED", "true");
    adminRequestMock.mockImplementation((path: string) => {
      if (path === "/auth/me") return Promise.resolve(owner);
      if (path === "/admin/restaurants-overview") return Promise.resolve([restaurantOverview]);
      return Promise.reject(new Error(`Unexpected path: ${path}`));
    });

    renderWithUser(<AdminShell><div>Workspace</div></AdminShell>);

    await waitFor(() => {
      expect(adminRequestMock).toHaveBeenCalledWith("/auth/me", "");
      expect(adminRequestMock).toHaveBeenCalledWith("/admin/restaurants-overview", "");
    });
    expect(routerReplaceMock).not.toHaveBeenCalled();
    expect(await screen.findByText("Owner Example")).toBeVisible();
    expect(screen.getByText("Workspace")).toBeVisible();
  });
});
