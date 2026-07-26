import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { ReactNode } from "react";

import DashboardPage from "./page";
import { renderWithUser } from "@/test/test-utils";
import type { ContactRequest, Conversation, DashboardStats, Restaurant, RestaurantOverview, User } from "@/lib/types";

const adminRequestMock = vi.hoisted(() => vi.fn());
const getTokenMock = vi.hoisted(() => vi.fn(() => "token-123"));

vi.mock("@/lib/api", () => ({
  adminRequest: adminRequestMock,
}));

vi.mock("@/lib/auth", () => ({
  getToken: getTokenMock,
}));

vi.mock("@/components/admin/AdminShell", () => ({
  default: ({ children }: { children: ReactNode }) => <main>{children}</main>,
}));

const owner: User = {
  id: 7,
  email: "owner@example.com",
  name: "Owner Example",
  role: "RESTAURANT_OWNER",
  is_active: true,
  created_at: "2026-01-01T00:00:00Z",
};

const superAdmin: User = {
  ...owner,
  id: 1,
  email: "admin@example.com",
  name: "Admin Example",
  role: "SUPER_ADMIN",
};

const overview: RestaurantOverview = {
  id: 11,
  owner_id: 7,
  theme_id: 1,
  name: "Bella Napoli",
  slug: "bella-napoli",
  city: "Berlin",
  email: "ciao@bella.example",
  hero_image: "/uploads/11/hero.png",
  is_published: true,
  created_at: "2026-01-01T00:00:00Z",
  owner_name: "Owner Example",
  owner_email: "owner@example.com",
  theme_name: "Classic",
  menu_items: 1,
  image_count: 1,
  reservation_count: 0,
  new_reservations: 0,
  new_orders: 0,
  conversation_count: 0,
  unanswered_count: 0,
  setup_percent: 95,
  checklist: {
    information: true,
    opening_hours: true,
    branding: true,
    menu: true,
    design: true,
    chatbot: true,
  },
};

const restaurant: Restaurant = {
  id: 11,
  owner_id: 7,
  theme_id: 1,
  name: "Bella Napoli",
  slug: "bella-napoli",
  tagline: "Fresh pasta",
  description: "Neighborhood Italian restaurant.",
  story: "",
  address: "Main Street 1",
  city: "Berlin",
  postal_code: "10115",
  phone: "+49 30 123456",
  email: "ciao@bella.example",
  google_maps_url: "",
  facebook_url: "",
  instagram_url: "",
  tiktok_url: "",
  opening_hours: "Mo-Fr 12:00-22:00",
  logo_url: "/uploads/11/logo.png",
  hero_image: "/uploads/11/hero.png",
  loading_video_url: "",
  loading_video_filename: "",
  loading_video_size_bytes: 0,
  reservation_url: "",
  primary_color: "#111111",
  secondary_color: "#f97316",
  background_color: "#ffffff",
  text_color: "#111827",
  font_family: "Inter",
  button_style: "rounded",
  homepage_style: "classic",
  menu_style: "grid",
  gallery_style: "masonry",
  reservations_enabled: true,
  ordering_enabled: true,
  delivery_enabled: true,
  pickup_enabled: true,
  dine_in_enabled: true,
  chatbot_enabled: true,
  ai_name: "AI Maitre d'",
  ai_welcome_message: "",
  ai_tone: "",
  ai_allowed_topics: "",
  ai_fallback_message: "",
  ai_escalation_message: "",
  ai_language: "German",
  ai_safety_instructions: "",
  is_published: true,
  created_at: "2026-01-01T00:00:00Z",
  categories: [
    {
      id: 1,
      name: "Pasta",
      description: "",
      sort_order: 1,
      items: [
        {
          id: 1,
          category_id: 1,
          name: "Tagliatelle",
          description: "",
          price: "14.00",
          image_url: "/uploads/11/tagliatelle.png",
          is_available: true,
          is_vegan: false,
          is_vegetarian: true,
          is_halal: false,
          allergens: "Gluten",
        },
      ],
    },
  ],
  images: [],
};

function dashboardStats(notificationHealth: DashboardStats["notification_health"]): DashboardStats {
  return {
    restaurants: 1,
    owners: 1,
    reservations: 0,
    conversations: 0,
    unanswered: 0,
    new_orders: 0,
    notification_health: notificationHealth,
  };
}

function mockDashboardRequests({
  stats,
  user,
  restaurants = [overview],
  notificationTestResult = {
    sent: true,
    status: "sent" as const,
    missing_config: [],
    message: "Test email sent to the configured notification inbox.",
  },
}: {
  stats: DashboardStats;
  user: User;
  restaurants?: RestaurantOverview[];
  notificationTestResult?: {
    sent: boolean;
    status: "sent" | "missing_config" | "send_failed";
    missing_config: string[];
    message: string;
  };
}) {
  adminRequestMock.mockImplementation((path: string, _token: string, options?: RequestInit) => {
    if (path === "/admin/dashboard") return Promise.resolve(stats);
    if (path === "/admin/restaurants-overview") return Promise.resolve(restaurants);
    if (path === "/auth/me") return Promise.resolve(user);
    if (path === "/admin/notifications/test-email" && options?.method === "POST") return Promise.resolve(notificationTestResult);
    if (path === "/admin/restaurants/11") return Promise.resolve(restaurant);
    if (path === "/admin/restaurants/11/orders") return Promise.resolve([]);
    if (path === "/admin/restaurants/11/reservations") return Promise.resolve([] satisfies ContactRequest[]);
    if (path === "/admin/restaurants/11/conversations") return Promise.resolve([] satisfies Conversation[]);
    return Promise.reject(new Error(`Unexpected path: ${path}`));
  });
}

describe("admin dashboard notification health", () => {
  beforeEach(() => {
    adminRequestMock.mockReset();
    getTokenMock.mockClear();
  });

  it("shows owner-visible fallback guidance when email notifications are missing", async () => {
    mockDashboardRequests({
      user: owner,
      stats: dashboardStats({
        enabled: false,
        status: "missing_config",
        missing_config: ["SMTP_HOST", "SMTP_FROM_EMAIL", "NOTIFICATION_TO_EMAIL"],
        message: "Email alerts are not fully configured. New orders and reservations are saved in RestaurantAI, but staff may not receive email notifications.",
      }),
    });

    renderWithUser(<DashboardPage />);

    expect(await screen.findByRole("heading", { name: "Email alerts need setup" })).toBeVisible();
    expect(screen.getByText(/saved in RestaurantAI/i)).toBeVisible();
    expect(screen.getByText(/SMTP_HOST, SMTP_FROM_EMAIL, NOTIFICATION_TO_EMAIL/)).toBeVisible();
    expect(screen.getByRole("button", { name: "Configure SMTP first" })).toBeDisabled();
    expect(screen.queryByText(/password/i)).not.toBeInTheDocument();
  });

  it("shows a ready state when email notifications are configured", async () => {
    mockDashboardRequests({
      user: superAdmin,
      restaurants: [],
      stats: dashboardStats({
        enabled: true,
        status: "configured",
        missing_config: [],
        message: "Email alerts are configured for new public orders and reservation requests.",
      }),
    });

    renderWithUser(<DashboardPage />);

    expect(await screen.findByRole("heading", { name: "Email alerts ready" })).toBeVisible();
    expect(screen.getByText(/new public orders and reservation requests/i)).toBeVisible();
    expect(screen.getByText("Configured")).toBeVisible();
    expect(screen.getByRole("button", { name: "Send test email" })).toBeEnabled();
  });

  it("lets an owner send a notification test email from the dashboard", async () => {
    mockDashboardRequests({
      user: owner,
      stats: dashboardStats({
        enabled: true,
        status: "configured",
        missing_config: [],
        message: "Email alerts are configured for new public orders and reservation requests.",
      }),
    });

    const { user } = renderWithUser(<DashboardPage />);

    const button = await screen.findByRole("button", { name: "Send test email" });
    await user.click(button);

    await waitFor(() => {
      expect(adminRequestMock).toHaveBeenCalledWith(
        "/admin/notifications/test-email",
        "token-123",
        { method: "POST" },
      );
    });
    expect(await screen.findByRole("status")).toHaveTextContent("Test email sent to the configured notification inbox.");
  });

  it("shows a safe failure message when the notification test action fails", async () => {
    mockDashboardRequests({
      user: superAdmin,
      restaurants: [],
      stats: dashboardStats({
        enabled: true,
        status: "configured",
        missing_config: [],
        message: "Email alerts are configured for new public orders and reservation requests.",
      }),
      notificationTestResult: {
        sent: false,
        status: "send_failed",
        missing_config: [],
        message: "Test email could not be sent. Check SMTP credentials, network access, and backend logs.",
      },
    });

    const { user } = renderWithUser(<DashboardPage />);

    await user.click(await screen.findByRole("button", { name: "Send test email" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Test email could not be sent.");
  });
});
