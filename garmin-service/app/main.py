from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_user_config
from app.garmin_client import GarminClient, GarminServiceError
from app.models import GarminStats, Recommendation, TrainingHistory
from app.recommendations import build_recommendation


app = FastAPI(title="Gaston Garmin Stats Service", version="0.1.0")
client = GarminClient()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/users/{user_id}/garmin/stats", response_model=GarminStats, response_model_by_alias=True)
def garmin_stats(user_id: str) -> GarminStats:
    _ensure_user(user_id)
    try:
        return client.stats(user_id)
    except GarminServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/users/{user_id}/garmin/training-history", response_model=TrainingHistory, response_model_by_alias=True)
def garmin_training_history(user_id: str) -> TrainingHistory:
    _ensure_user(user_id)
    try:
        return client.training_history(user_id)
    except GarminServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/users/{user_id}/recommendation", response_model=Recommendation, response_model_by_alias=True)
def recommendation(user_id: str) -> Recommendation:
    _ensure_user(user_id)
    try:
        stats = client.stats(user_id)
        history = client.training_history(user_id)
    except GarminServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return build_recommendation(stats, history)


def _ensure_user(user_id: str) -> None:
    try:
        get_user_config(user_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="User profile is not configured.") from exc
