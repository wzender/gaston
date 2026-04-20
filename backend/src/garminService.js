import { garminServiceUrl } from "./config.js";

export class GarminServiceClient {
  constructor({ baseUrl = garminServiceUrl(), fetchImpl = fetch } = {}) {
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.fetch = fetchImpl;
  }

  async dashboard(userId) {
    const [stats, trainingHistory, recommendation] = await Promise.all([
      this.getJson(`/users/${encodeURIComponent(userId)}/garmin/stats`),
      this.getJson(`/users/${encodeURIComponent(userId)}/garmin/training-history`),
      this.getJson(`/users/${encodeURIComponent(userId)}/recommendation`)
    ]);

    return {
      userId,
      status: "data-loaded",
      stats,
      trainingHistory,
      recommendation,
      units: {
        distance: "km",
        velocity: "km/h"
      },
      updatedAt: stats.timestamp
    };
  }

  async getJson(path) {
    const response = await this.fetch(`${this.baseUrl}${path}`);
    if (!response.ok) {
      const message = await safeErrorMessage(response);
      throw new GarminServiceRequestError(message, response.status);
    }
    return response.json();
  }
}

export class GarminServiceRequestError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "GarminServiceRequestError";
    this.status = status;
  }
}

async function safeErrorMessage(response) {
  try {
    const payload = await response.json();
    return payload.detail || "Garmin data is unavailable.";
  } catch (_error) {
    return "Garmin data is unavailable.";
  }
}
