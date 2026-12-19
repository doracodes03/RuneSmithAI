"""RuneSmith FastAPI application."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.generator import QuestGenerationError, generate_quest
from app.image_service import find_realm_image
from app.schemas import QuestHistoryResponse, QuestRequest, QuestResponse
from app.storage import get_last_quests, save_quest

app = FastAPI(
    title="RuneSmith API",
    description="Generate original fantasy quests.",
    version="0.1.0",
)

IMAGE_DIR = Path("assets/image_cache")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/realm-images", StaticFiles(directory=str(IMAGE_DIR)), name="realm-images")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "RuneSmith"}


@app.post("/generate-quest", response_model=QuestResponse)
def create_quest(payload: QuestRequest) -> QuestResponse:
    try:
        quest = generate_quest(payload.realm, payload.challenge_tier)
        image = find_realm_image(quest.image_search_query)
        save_quest(quest)
        return QuestResponse(quest=quest, image=image)
    except QuestGenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/last-quests", response_model=QuestHistoryResponse)
def last_quests() -> QuestHistoryResponse:
    quests = get_last_quests()
    return QuestHistoryResponse(quests=quests, count=len(quests))
