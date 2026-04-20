from app.config import default_target_velocity_kmh
from app.models import GarminStats, Recommendation, TrainingHistory


HIGH_ZONE_LABELS = {"zone 4", "zone 5", "threshold", "anaerobic", "maximum", "max", "high"}


def _is_high_zone(stats: GarminStats) -> bool:
    if stats.heart_rate_zone_number is not None:
        return stats.heart_rate_zone_number >= 4

    if not stats.heart_rate_zone:
        return False

    normalized = stats.heart_rate_zone.lower()
    return any(label in normalized for label in HIGH_ZONE_LABELS)


def build_recommendation(stats: GarminStats, history: TrainingHistory) -> Recommendation:
    if stats.heart_rate_bpm is None or not stats.heart_rate_zone or stats.steps is None:
        return Recommendation(
            user_id=stats.user_id,
            text="Not enough data",
            target_velocity_kmh=None,
            reason="Garmin did not return enough current stats to calculate a recommendation.",
        )

    base_velocity = default_target_velocity_kmh()
    high_recent_activity = history.total_distance_km >= 25 or history.activity_count >= 6
    low_recent_activity = history.total_distance_km <= 10 and history.activity_count <= 3

    if _is_high_zone(stats):
        target = max(4.0, base_velocity - 1.0)
        return Recommendation(
            user_id=stats.user_id,
            text=f"Slow down to {target:g} km/h",
            target_velocity_kmh=target,
            reason="Current Garmin heart-rate zone is high.",
        )

    if high_recent_activity:
        return Recommendation(
            user_id=stats.user_id,
            text="Rest or recover",
            target_velocity_kmh=0,
            reason="Recent training history shows high activity.",
        )

    if low_recent_activity:
        target = base_velocity + 1.0
        return Recommendation(
            user_id=stats.user_id,
            text=f"Increase to {target:g} km/h",
            target_velocity_kmh=target,
            reason="Heart-rate zone is manageable and recent training load is low.",
        )

    return Recommendation(
        user_id=stats.user_id,
        text=f"Maintain {base_velocity:g} km/h",
        target_velocity_kmh=base_velocity,
        reason="Current stats and recent activity look balanced.",
    )
