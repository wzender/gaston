import "dotenv/config";

export function configuredUserIds(env = process.env) {
  return (env.USER_IDS || "maya,noam")
    .split(",")
    .map((userId) => userId.trim())
    .filter(Boolean);
}

export function userEnvKey(userId, suffix) {
  return `USER_${userId.toUpperCase().replaceAll("-", "_")}_${suffix}`;
}

export function publicProfiles(env = process.env) {
  return configuredUserIds(env).map((userId) => {
    const displayName = env[userEnvKey(userId, "DISPLAY_NAME")] || titleCase(userId);
    return {
      userId,
      displayName,
      profileColor: env[userEnvKey(userId, "PROFILE_COLOR")] || "#e50914",
      avatarInitials: env[userEnvKey(userId, "AVATAR_INITIALS")] || displayName.slice(0, 2).toUpperCase()
    };
  });
}

export function isConfiguredUser(userId, env = process.env) {
  return configuredUserIds(env).includes(userId);
}

export function garminServiceUrl(env = process.env) {
  return env.GARMIN_SERVICE_URL || "http://localhost:8000";
}

function titleCase(value) {
  return value
    .split(/[-_]/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}
