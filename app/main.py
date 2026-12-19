"""RuneSmith FastAPI application."""
from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

from app.generator import QuestGenerationError, generate_quest
from app.schemas import QuestHistoryResponse, QuestRequest, QuestResponse
from app.storage import get_last_quests, save_quest

app = FastAPI(
    title="RuneSmith API",
    description="Generate original fantasy quests with AI.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "RuneSmith"}


@app.post("/generate-quest", response_model=QuestResponse)
def create_quest(payload: QuestRequest) -> QuestResponse:
    try:
        quest = generate_quest(payload.realm, payload.challenge_tier)
        save_quest(quest)
        return QuestResponse(quest=quest)
    except QuestGenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/last-quests", response_model=QuestHistoryResponse)
def last_quests() -> QuestHistoryResponse:
    quests = get_last_quests()
    return QuestHistoryResponse(quests=quests, count=len(quests))
