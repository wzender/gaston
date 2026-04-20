import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";

import { App } from "./App.jsx";

beforeEach(() => {
  vi.restoreAllMocks();
});

test("loads profiles and then shows a metric dashboard", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url) => {
      if (url.endsWith("/api/users")) {
        return jsonResponse({
          users: [
            {
              userId: "maya",
              displayName: "Maya",
              profileColor: "#e50914",
              avatarInitials: "MA"
            }
          ]
        });
      }

      return jsonResponse({
        userId: "maya",
        status: "data-loaded",
        stats: {
          userId: "maya",
          heartRateBpm: 132,
          heartRateZone: "Zone 2",
          steps: 6840,
          timestamp: "2026-04-20T10:00:00Z"
        },
        trainingHistory: {
          userId: "maya",
          windowDays: 14,
          activities: [],
          totalDistanceKm: 9.2,
          activityCount: 2
        },
        recommendation: {
          userId: "maya",
          text: "Increase to 7 km/h",
          targetVelocityKmh: 7,
          reason: "Heart-rate zone is manageable and recent training load is low.",
          metricUnits: true
        },
        units: {
          distance: "km",
          velocity: "km/h"
        },
        updatedAt: "2026-04-20T10:00:00Z"
      });
    })
  );

  render(<App />);

  expect(await screen.findByText("Who's training?")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: /maya/i }));

  await waitFor(() => {
    expect(screen.getByText("Increase to 7 km/h")).toBeInTheDocument();
  });
  expect(screen.getByText("7 km/h")).toBeInTheDocument();
  expect(screen.getByText("9.2 km")).toBeInTheDocument();
  expect(screen.getByText("Training videos coming soon")).toBeInTheDocument();
});

function jsonResponse(payload, ok = true) {
  return {
    ok,
    json: async () => payload
  };
}
