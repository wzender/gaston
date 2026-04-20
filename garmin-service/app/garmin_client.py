from datetime import UTC, date, datetime, timedelta
from typing import Any

from app.config import get_user_config, training_history_days, use_mock_garmin
from app.models import GarminStats, TrainingActivity, TrainingHistory


class GarminServiceError(RuntimeError):
    pass


class GarminClient:
    def stats(self, user_id: str) -> GarminStats:
        if use_mock_garmin():
            return self._mock_stats(user_id)
        return self._real_stats(user_id)

    def training_history(self, user_id: str) -> TrainingHistory:
        if use_mock_garmin():
            return self._mock_training_history(user_id)
        return self._real_training_history(user_id)

    def _mock_stats(self, user_id: str) -> GarminStats:
        get_user_config(user_id)
        now = datetime.now(UTC).isoformat()
        variants = {
            "maya": {"heart": 132, "zone": "Zone 2", "zone_number": 2, "steps": 6840},
            "noam": {"heart": 156, "zone": "Zone 4", "zone_number": 4, "steps": 10320},
        }
        data = variants.get(user_id, {"heart": 128, "zone": "Zone 2", "zone_number": 2, "steps": 5400})
        return GarminStats(
            user_id=user_id,
            heart_rate_bpm=data["heart"],
            heart_rate_zone=data["zone"],
            heart_rate_zone_number=data["zone_number"],
            steps=data["steps"],
            timestamp=now,
        )

    def _mock_training_history(self, user_id: str) -> TrainingHistory:
        get_user_config(user_id)
        now = datetime.now(UTC)
        activities = [
            TrainingActivity(
                activity_id=f"{user_id}-run-1",
                activity_type="running",
                distance_km=4.2,
                duration_minutes=42,
                average_velocity_kmh=6.0,
                heart_rate_zone="Zone 2",
                start_time=(now - timedelta(days=2)).isoformat(),
            ),
            TrainingActivity(
                activity_id=f"{user_id}-run-2",
                activity_type="running",
                distance_km=5.0,
                duration_minutes=48,
                average_velocity_kmh=6.25,
                heart_rate_zone="Zone 3",
                start_time=(now - timedelta(days=5)).isoformat(),
            ),
        ]
        if user_id == "noam":
            activities.append(
                TrainingActivity(
                    activity_id=f"{user_id}-run-3",
                    activity_type="running",
                    distance_km=18.5,
                    duration_minutes=180,
                    average_velocity_kmh=6.17,
                    heart_rate_zone="Zone 3",
                    start_time=(now - timedelta(days=7)).isoformat(),
                )
            )

        return self._history_from_activities(user_id, activities)

    def _real_client(self, user_id: str) -> Any:
        user = get_user_config(user_id)
        if not user.garmin_email or not user.garmin_password:
            raise GarminServiceError("Garmin credentials are not configured for this user.")

        try:
            from garminconnect import Garmin
        except ImportError as exc:
            raise GarminServiceError("python-garminconnect is not installed.") from exc

        try:
            client = Garmin(user.garmin_email, user.garmin_password)
            client.login()
            return client
        except Exception as exc:  # pragma: no cover - depends on Garmin.
            raise GarminServiceError("Unable to connect to Garmin.") from exc

    def _real_stats(self, user_id: str) -> GarminStats:
        client = self._real_client(user_id)
        today = date.today().isoformat()
        try:
            summary = client.get_user_summary(today)
        except Exception as exc:  # pragma: no cover - depends on Garmin.
            raise GarminServiceError("Unable to fetch Garmin stats.") from exc

        zone = summary.get("heartRateZone") or summary.get("currentHeartRateZone")
        zone_number = summary.get("heartRateZoneNumber") or summary.get("currentHeartRateZoneNumber")
        heart_rate = (
            summary.get("lastSevenDaysAvgRestingHeartRate")
            or summary.get("restingHeartRate")
            or summary.get("maxHeartRate")
        )

        return GarminStats(
            user_id=user_id,
            heart_rate_bpm=_safe_int(heart_rate),
            heart_rate_zone=str(zone) if zone is not None else None,
            heart_rate_zone_number=_safe_int(zone_number),
            steps=_safe_int(summary.get("totalSteps") or summary.get("steps")),
            timestamp=datetime.now(UTC).isoformat(),
        )

    def _real_training_history(self, user_id: str) -> TrainingHistory:
        client = self._real_client(user_id)
        days = training_history_days()
        try:
            raw_activities = client.get_activities(0, 20)
        except Exception as exc:  # pragma: no cover - depends on Garmin.
            raise GarminServiceError("Unable to fetch Garmin training history.") from exc

        cutoff = datetime.now(UTC) - timedelta(days=days)
        activities: list[TrainingActivity] = []
        for item in raw_activities:
            start_time = _parse_datetime(item.get("startTimeGMT") or item.get("startTimeLocal"))
            if start_time and start_time < cutoff:
                continue

            distance_km = _meters_to_km(item.get("distance"))
            duration_minutes = _seconds_to_minutes(item.get("duration"))
            activities.append(
                TrainingActivity(
                    activity_id=str(item.get("activityId") or item.get("id") or len(activities)),
                    activity_type=str(item.get("activityType", {}).get("typeKey", "activity")),
                    distance_km=distance_km,
                    duration_minutes=duration_minutes,
                    average_velocity_kmh=_average_velocity(distance_km, duration_minutes),
                    heart_rate_zone=None,
                    start_time=(start_time or datetime.now(UTC)).isoformat(),
                )
            )

        return self._history_from_activities(user_id, activities)

    def _history_from_activities(self, user_id: str, activities: list[TrainingActivity]) -> TrainingHistory:
        return TrainingHistory(
            user_id=user_id,
            window_days=training_history_days(),
            activities=activities,
            total_distance_km=round(sum(activity.distance_km for activity in activities), 2),
            activity_count=len(activities),
        )


def _safe_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _meters_to_km(value: Any) -> float:
    try:
        return round(float(value or 0) / 1000, 2)
    except (TypeError, ValueError):
        return 0.0


def _seconds_to_minutes(value: Any) -> float:
    try:
        return round(float(value or 0) / 60, 1)
    except (TypeError, ValueError):
        return 0.0


def _average_velocity(distance_km: float, duration_minutes: float) -> float | None:
    if duration_minutes <= 0:
        return None
    return round(distance_km / (duration_minutes / 60), 2)


def _parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)
