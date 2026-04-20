from pydantic import BaseModel, Field


class GarminStats(BaseModel):
    user_id: str = Field(alias="userId")
    heart_rate_bpm: int | None = Field(default=None, alias="heartRateBpm")
    heart_rate_zone: str | None = Field(default=None, alias="heartRateZone")
    heart_rate_zone_number: int | None = Field(default=None, alias="heartRateZoneNumber")
    steps: int | None = None
    timestamp: str

    model_config = {"populate_by_name": True}


class TrainingActivity(BaseModel):
    activity_id: str = Field(alias="activityId")
    activity_type: str = Field(alias="activityType")
    distance_km: float = Field(alias="distanceKm")
    duration_minutes: float = Field(alias="durationMinutes")
    average_velocity_kmh: float | None = Field(default=None, alias="averageVelocityKmh")
    heart_rate_zone: str | None = Field(default=None, alias="heartRateZone")
    start_time: str = Field(alias="startTime")

    model_config = {"populate_by_name": True}


class TrainingHistory(BaseModel):
    user_id: str = Field(alias="userId")
    window_days: int = Field(alias="windowDays")
    activities: list[TrainingActivity]
    total_distance_km: float = Field(alias="totalDistanceKm")
    activity_count: int = Field(alias="activityCount")

    model_config = {"populate_by_name": True}


class Recommendation(BaseModel):
    user_id: str = Field(alias="userId")
    text: str
    target_velocity_kmh: float | None = Field(default=None, alias="targetVelocityKmh")
    reason: str
    metric_units: bool = Field(default=True, alias="metricUnits")

    model_config = {"populate_by_name": True}
