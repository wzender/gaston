from datetime import UTC, datetime

from app.models import GarminStats, TrainingHistory
from app.recommendations import build_recommendation


def stats(zone: str | None = "Zone 2", zone_number: int | None = 2, heart_rate: int | None = 130) -> GarminStats:
    return GarminStats(
        user_id="maya",
        heart_rate_bpm=heart_rate,
        heart_rate_zone=zone,
        heart_rate_zone_number=zone_number,
        steps=6000,
        timestamp=datetime.now(UTC).isoformat(),
    )


def history(total_distance: float, activity_count: int) -> TrainingHistory:
    return TrainingHistory(
        user_id="maya",
        window_days=14,
        activities=[],
        total_distance_km=total_distance,
        activity_count=activity_count,
    )


def test_high_zone_slows_down_with_target_velocity():
    recommendation = build_recommendation(stats(zone="Zone 4", zone_number=4), history(8, 2))

    assert recommendation.text == "Slow down to 5 km/h"
    assert recommendation.target_velocity_kmh == 5


def test_low_training_load_increases_with_target_velocity():
    recommendation = build_recommendation(stats(), history(8, 2))

    assert recommendation.text == "Increase to 7 km/h"
    assert recommendation.target_velocity_kmh == 7


def test_high_recent_activity_recommends_recovery():
    recommendation = build_recommendation(stats(), history(30, 4))

    assert recommendation.text == "Rest or recover"
    assert recommendation.target_velocity_kmh == 0


def test_balanced_activity_maintains_velocity():
    recommendation = build_recommendation(stats(), history(15, 4))

    assert recommendation.text == "Maintain 6 km/h"
    assert recommendation.target_velocity_kmh == 6


def test_missing_data_returns_fallback():
    recommendation = build_recommendation(stats(zone=None, zone_number=None, heart_rate=None), history(15, 4))

    assert recommendation.text == "Not enough data"
    assert recommendation.target_velocity_kmh is None
