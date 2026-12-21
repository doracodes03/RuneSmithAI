"""RuneSmith FastAPI application."""
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from app.generator import QuestGenerationError, generate_quest
from app.image_service import find_realm_image
from app.schemas import QuestHistoryResponse, QuestRequest, QuestResponse
from app.storage import get_last_quests, save_quest

logger = logging.getLogger(__name__)
app = FastAPI(title="RuneSmith API", description="Generate original fantasy quests.", version="0.1.0")


@app.exception_handler(RequestValidationError)
async def request_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return concise, consistent 400 errors for invalid generation inputs."""
    try:
        body = await request.json()
    except ValueError:
        body = None
    realm_value = body.get("realm") if isinstance(body, dict) else None
    tier_value = body.get("challenge_tier") if isinstance(body, dict) else None
    if (
        not isinstance(realm_value, str)
        or not realm_value.strip()
        or tier_value is None
        or tier_value == ""
    ):
        detail = "Both realm and challenge_tier are required."
    else:
        detail = (
            "Invalid inputs: realm must be one of the predefined options and "
            "challenge_tier must be between 1 and 5."
        )
    return JSONResponse(status_code=400, content={"detail": detail})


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
    except QuestGenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    # Image retrieval is optional; it must not discard a successfully generated quest.
    image = None
    try:
        image = find_realm_image(quest.image_search_query)
    except Exception:
        logger.exception("SerpAPI image retrieval failed; returning quest without image.")
    save_quest(quest)
    return QuestResponse(quest=quest, image=image)

@app.get("/last-quests", response_model=QuestHistoryResponse)
def last_quests() -> QuestHistoryResponse:
    quests = get_last_quests()
    return QuestHistoryResponse(quests=quests, count=len(quests))
