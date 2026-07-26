"use client";

import { FormEvent, useEffect, useState } from "react";

import PublicShell from "@/components/PublicShell";
import request from "@/lib/api";

const inputClass = "min-h-12 w-full rounded-xl border border-black/15 bg-white px-4 py-3 text-base sm:text-sm";

function parseHours(openingHours: string) {
  try {
    return JSON.parse(openingHours) as Record<string, string>;
  } catch {
    return { hours: openingHours };
  }
}

function getLocalDateTimeInputMin() {
  const now = new Date();
  now.setSeconds(0, 0);
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 16);
}

function cleanFormString(formData: FormData, field: string) {
  return String(formData.get(field) || "").trim();
}

export default function ContactPage() {
  const [status, setStatus] = useState("");
  const [reservationDateTimeMin, setReservationDateTimeMin] = useState("");

  useEffect(() => {
    setReservationDateTimeMin(getLocalDateTimeInputMin());
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("Sending...");
    const form = new FormData(event.currentTarget);
    const partySize = cleanFormString(form, "party_size");
    try {
      await request("/contact", {
        method: "POST",
        body: JSON.stringify({
          name: cleanFormString(form, "name"),
          email: cleanFormString(form, "email"),
          phone: cleanFormString(form, "phone"),
          party_size: partySize ? Number(partySize) : null,
          requested_at: cleanFormString(form, "requested_at"),
          message: cleanFormString(form, "message"),
        }),
      });
      event.currentTarget.reset();
      setStatus("Thank you. We will contact you shortly to confirm.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Could not send request.");
    }
  }

  return (
    <PublicShell>
      {(restaurant) => {
        const hours = parseHours(restaurant.opening_hours);

        return (
          <main>
            <section className="bg-ink px-6 pb-20 pt-36 text-center text-white">
              <p className="text-sm font-bold uppercase tracking-[0.3em] text-orange-300">Come by</p>
              <h1 className="mt-4 text-5xl font-semibold sm:text-6xl">Visit and reserve</h1>
              <p className="mx-auto mt-5 max-w-xl text-stone-400">Send a reservation request or ask the AI Maître d&apos; for thoughtful guidance before you visit.</p>
            </section>
            <section className="mx-auto grid max-w-6xl gap-12 px-6 py-20 lg:grid-cols-[.8fr_1.2fr]">
              <div>
                <h2 className="text-4xl font-semibold">Find us</h2>
                <div className="mt-7 space-y-6 text-stone-600">
                  <div><p className="font-semibold text-ink">Address</p><p>{restaurant.address}<br />{restaurant.postal_code} {restaurant.city}</p></div>
                  <div><p className="font-semibold text-ink">Contact</p><p>{restaurant.phone}<br />{restaurant.email}</p></div>
                  <div>
                    <p className="font-semibold text-ink">Opening hours</p>
                    <div className="mt-2 rounded-2xl bg-white p-4 shadow-sm">
                      {Object.entries(hours).map(([day, value]) => (
                        <p key={day} className="flex justify-between gap-4 border-b border-black/5 py-2 text-sm last:border-0">
                          <span className="capitalize">{day}</span><span className="font-semibold">{value}</span>
                        </p>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
              <form id="reservation" onSubmit={submit} className="rounded-3xl bg-white p-7 shadow-soft sm:p-10">
                <p className="text-sm font-bold uppercase tracking-[0.25em] text-tomato">Request a table</p>
                <h2 className="mt-3 text-4xl font-semibold">We will save you a seat.</h2>
                <p className="mt-2 text-sm text-stone-500">Requests are confirmed by our team by phone or email.</p>
                <div className="mt-8 grid gap-4 sm:grid-cols-2">
                  <input className={inputClass} name="name" placeholder="Your name" autoComplete="name" required minLength={2} maxLength={120} />
                  <input className={inputClass} name="email" type="email" inputMode="email" autoComplete="email" placeholder="Email address" required maxLength={255} />
                  <input className={inputClass} name="phone" type="tel" inputMode="tel" autoComplete="tel" maxLength={80} placeholder="Phone number" />
                  <input className={inputClass} name="party_size" type="number" inputMode="numeric" min="1" max="100" placeholder="Guests" />
                  <input className={`${inputClass} sm:col-span-2`} name="requested_at" type="datetime-local" min={reservationDateTimeMin || undefined} />
                  <textarea className={`${inputClass} min-h-32 sm:col-span-2`} name="message" maxLength={1200} placeholder="Anything we should know?" />
                </div>
                <button className="mt-5 min-h-12 w-full rounded-xl bg-tomato px-6 py-4 font-semibold text-white hover:bg-red-700">
                  Send reservation request
                </button>
                {status && <p className="mt-4 text-center text-sm text-stone-600">{status}</p>}
              </form>
            </section>
          </main>
        );
      }}
    </PublicShell>
  );
}
