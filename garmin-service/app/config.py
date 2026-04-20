import os
from dataclasses import dataclass


@dataclass(frozen=True)
class UserConfig:
    user_id: str
    display_name: str
    profile_color: str
    avatar_initials: str
    garmin_email: str | None
    garmin_password: str | None


def _env_key(user_id: str, suffix: str) -> str:
    normalized = user_id.upper().replace("-", "_")
    return f"USER_{normalized}_{suffix}"


def configured_user_ids() -> list[str]:
    raw = os.getenv("USER_IDS", "maya,noam")
    return [item.strip() for item in raw.split(",") if item.strip()]


def get_user_config(user_id: str) -> UserConfig:
    if user_id not in configured_user_ids():
        raise KeyError(user_id)

    display_name = os.getenv(_env_key(user_id, "DISPLAY_NAME"), user_id.title())
    profile_color = os.getenv(_env_key(user_id, "PROFILE_COLOR"), "#e50914")
    avatar_initials = os.getenv(_env_key(user_id, "AVATAR_INITIALS"), display_name[:2].upper())
    garmin_email = os.getenv(_env_key(user_id, "GARMIN_EMAIL"))
    garmin_password = os.getenv(_env_key(user_id, "GARMIN_PASSWORD"))

    return UserConfig(
        user_id=user_id,
        display_name=display_name,
        profile_color=profile_color,
        avatar_initials=avatar_initials,
        garmin_email=garmin_email,
        garmin_password=garmin_password,
    )


def use_mock_garmin() -> bool:
    return os.getenv("GARMIN_USE_MOCK", "true").lower() in {"1", "true", "yes", "on"}


def training_history_days() -> int:
    raw_value = os.getenv("TRAINING_HISTORY_DAYS", "14")
    try:
        value = int(raw_value)
    except ValueError:
        return 14
    return max(1, min(value, 60))


def default_target_velocity_kmh() -> float:
    raw_value = os.getenv("DEFAULT_TARGET_VELOCITY_KMH", "6")
    try:
        return float(raw_value)
    except ValueError:
        return 6.0
