import cors from "cors";
import express from "express";

import { isConfiguredUser, publicProfiles } from "./config.js";
import { GarminServiceClient, GarminServiceRequestError } from "./garminService.js";

export function createApp({ garminClient = new GarminServiceClient(), env = process.env } = {}) {
  const app = express();

  app.use(cors({ origin: true }));
  app.use(express.json());

  app.get("/health", (_request, response) => {
    response.json({ status: "ok" });
  });

  app.get("/api/users", (_request, response) => {
    response.json({ users: publicProfiles(env) });
  });

  app.get("/api/users/:userId/dashboard", async (request, response) => {
    const { userId } = request.params;

    if (!isConfiguredUser(userId, env)) {
      response.status(404).json({ error: "User profile is not configured." });
      return;
    }

    try {
      const dashboard = await garminClient.dashboard(userId);
      response.json(dashboard);
    } catch (error) {
      if (error instanceof GarminServiceRequestError) {
        response.status(502).json({
          error: "Garmin data is unavailable.",
          status: "garmin-data-unavailable"
        });
        return;
      }

      response.status(500).json({
        error: "Dashboard data is unavailable.",
        status: "garmin-data-unavailable"
      });
    }
  });

  return app;
}
