import assert from "node:assert/strict";
import test from "node:test";

import request from "supertest";

import { createApp } from "../src/server.js";

const env = {
  USER_IDS: "maya,noam",
  USER_MAYA_DISPLAY_NAME: "Maya",
  USER_MAYA_PROFILE_COLOR: "#e50914",
  USER_MAYA_AVATAR_INITIALS: "MA",
  USER_MAYA_GARMIN_EMAIL: "secret@example.com",
  USER_MAYA_GARMIN_PASSWORD: "super-secret"
};

test("lists public profiles without credentials", async () => {
  const app = createApp({ env, garminClient: fakeGarminClient() });
  const response = await request(app).get("/api/users").expect(200);

  assert.equal(response.body.users[0].userId, "maya");
  assert.equal(response.body.users[0].displayName, "Maya");
  assert.equal(response.text.includes("super-secret"), false);
  assert.equal(response.text.includes("secret@example.com"), false);
});

test("returns normalized dashboard data", async () => {
  const app = createApp({ env, garminClient: fakeGarminClient() });
  const response = await request(app).get("/api/users/maya/dashboard").expect(200);

  assert.equal(response.body.status, "data-loaded");
  assert.equal(response.body.units.distance, "km");
  assert.equal(response.body.units.velocity, "km/h");
  assert.equal(response.body.recommendation.targetVelocityKmh, 7);
});

test("rejects unconfigured profile requests", async () => {
  const app = createApp({ env, garminClient: fakeGarminClient() });
  const response = await request(app).get("/api/users/unknown/dashboard").expect(404);

  assert.equal(response.body.error, "User profile is not configured.");
});

test("maps Garmin service failure to a clear status", async () => {
  const app = createApp({
    env,
    garminClient: {
      async dashboard() {
        throw new Error("network broke");
      }
    }
  });
  const response = await request(app).get("/api/users/maya/dashboard").expect(500);

  assert.equal(response.body.status, "garmin-data-unavailable");
  assert.equal(response.text.includes("secret"), false);
});

function fakeGarminClient() {
  return {
    async dashboard(userId) {
      return {
        userId,
        status: "data-loaded",
        stats: {
          userId,
          heartRateBpm: 132,
          heartRateZone: "Zone 2",
          steps: 6840,
          timestamp: "2026-04-20T10:00:00Z"
        },
        trainingHistory: {
          userId,
          windowDays: 14,
          activities: [],
          totalDistanceKm: 9.2,
          activityCount: 2
        },
        recommendation: {
          userId,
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
      };
    }
  };
}
