const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl();

function defaultApiBaseUrl() {
  if (typeof window === "undefined") {
    return "http://localhost:4000";
  }

  return window.location.protocol + "//" + window.location.hostname + ":4000";
}

export async function fetchProfiles() {
  const response = await fetch(API_BASE_URL + "/api/users");
  if (!response.ok) {
    throw new Error("Unable to load profiles.");
  }
  return response.json();
}

export async function fetchDashboard(userId) {
  const response = await fetch(API_BASE_URL + "/api/users/" + encodeURIComponent(userId) + "/dashboard");
  if (!response.ok) {
    throw new Error("Garmin data is unavailable.");
  }
  return response.json();
}
