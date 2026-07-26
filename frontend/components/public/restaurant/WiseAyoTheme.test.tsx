import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import WiseAyoTheme from "./WiseAyoTheme";
import { localWiseAyoRestaurant } from "@/lib/mockRestaurants";
import { renderWithUser } from "@/test/test-utils";

const requestMock = vi.hoisted(() => vi.fn());

vi.mock("@/lib/api", () => ({
  default: requestMock,
}));

describe("WiseAyoTheme reservations", () => {
  beforeEach(() => {
    requestMock.mockReset();
  });

  it("submits reservation requests through the public API", async () => {
    requestMock.mockResolvedValueOnce({});
    const { user } = renderWithUser(<WiseAyoTheme restaurant={localWiseAyoRestaurant} />);

    fireEvent.change(screen.getByLabelText("Date"), {
      target: { value: "2099-08-15" },
    });
    await user.selectOptions(screen.getByLabelText("Time"), "7:00 PM");
    await user.type(screen.getByLabelText("Full Name"), "  Maya Carter  ");
    await user.selectOptions(screen.getByLabelText("Guests"), "4");
    await user.type(screen.getByLabelText("Email"), "maya@example.com");
    await user.type(screen.getByLabelText("Phone"), "  555 111 2222  ");
    fireEvent.click(screen.getByLabelText("Outdoor"));
    await user.type(screen.getByLabelText("Special Requests"), "Birthday dinner");
    await user.click(screen.getByRole("button", { name: "Confirm Reservation" }));

    await waitFor(() => {
      expect(requestMock).toHaveBeenCalledWith(
        "/restaurants/wise-and-ayo/reservations",
        expect.objectContaining({ method: "POST" }),
      );
    });

    const [, requestOptions] = requestMock.mock.calls[0];
    expect(JSON.parse(requestOptions.body as string)).toEqual({
      name: "Maya Carter",
      email: "maya@example.com",
      phone: "555 111 2222",
      party_size: 4,
      requested_at: "2099-08-15 7:00 PM",
      message: "Seating preference: Outdoor\nSpecial requests: Birthday dinner",
    });
    expect(await screen.findByText(/Thank you, Maya Carter/)).toBeVisible();
    expect(screen.getByLabelText("Full Name")).toHaveValue("");
  });

  it("keeps the form filled when the API rejects the reservation", async () => {
    requestMock.mockRejectedValueOnce(new Error("Reservations are disabled for this restaurant"));
    const { user } = renderWithUser(<WiseAyoTheme restaurant={localWiseAyoRestaurant} />);

    fireEvent.change(screen.getByLabelText("Date"), {
      target: { value: "2099-08-15" },
    });
    await user.selectOptions(screen.getByLabelText("Time"), "8:00 PM");
    await user.type(screen.getByLabelText("Full Name"), "Maya Carter");
    await user.selectOptions(screen.getByLabelText("Guests"), "2");
    await user.type(screen.getByLabelText("Email"), "maya@example.com");
    await user.click(screen.getByRole("button", { name: "Confirm Reservation" }));

    expect(await screen.findByText("Reservations are disabled for this restaurant")).toBeVisible();
    expect(screen.getByLabelText("Full Name")).toHaveValue("Maya Carter");
  });

  it("prevents reservation submission when reservations are disabled", () => {
    renderWithUser(
      <WiseAyoTheme
        restaurant={{
          ...localWiseAyoRestaurant,
          reservations_enabled: false,
        }}
      />,
    );

    expect(screen.getByRole("button", { name: "Reservations Unavailable" })).toBeDisabled();
    expect(screen.getByLabelText("Date")).toBeDisabled();
    expect(screen.getByText(/Reservations are currently unavailable/i)).toBeVisible();
    expect(requestMock).not.toHaveBeenCalled();
  });
});
