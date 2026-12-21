"""Gemini-powered structured quest generation."""
import json
from google import genai
from app.prompts import QUEST_SYSTEM_PROMPT, build_quest_prompt
from app.schemas import Quest, QuestRequest
from app.settings import settings
from app.storage import get_last_quests

class QuestGenerationError(RuntimeError):
    """Raised when the model cannot produce a valid quest."""

def generate_quest(realm: str, tier: int) -> Quest:
    """Generate and validate a quest using the configured Gemini model."""
    try:
        request = QuestRequest(realm=realm, challenge_tier=tier)
    except ValueError as exc:
        raise QuestGenerationError(
            "Invalid inputs: realm must be one of the predefined options and "
            "challenge_tier must be between 1 and 5."
        ) from exc
    realm, tier = request.realm, request.challenge_tier
    if not settings.gemini_api_key:
        raise QuestGenerationError("Gemini API key is missing. Set GEMINI_API_KEY in your .env file.")
    recent_quests = get_last_quests()
    recent_titles = [quest.title for quest in recent_quests]
    try:
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=build_quest_prompt(realm, tier, recent_titles),
            config={"system_instruction": QUEST_SYSTEM_PROMPT,
                    "response_mime_type": "application/json", "temperature": 0.8},
        )
        if not response.text:
            raise QuestGenerationError("The AI model returned an empty response.")
        data = json.loads(response.text)
        data["realm"] = realm
        data["challenge_tier"] = tier
        if realm == "Enchanted Forest" and tier == 3:
            objective = data.get("main_objective", "")
            if isinstance(objective, str) and (
                "seal the ancient curse" not in objective.casefold()
                or "tier 3 challenges" not in objective.casefold()
            ):
                data["main_objective"] = (
                    f"{objective.rstrip('. ')}. The mission is to seal the ancient curse "
                    "and overcome the tier 3 challenges."
                )
        quest = Quest.model_validate(data)
        previous_titles = {title.casefold() for title in recent_titles}
        if quest.title.casefold() in previous_titles:
            original_title = quest.title
            suffix = 2
            while f"{original_title} ({suffix})".casefold() in previous_titles:
                suffix += 1
            quest.title = f"{original_title[: max(3, 96 - len(str(suffix)))]} ({suffix})"
        return quest
    except QuestGenerationError:
        raise
    except (json.JSONDecodeError, ValueError, TypeError, KeyError) as exc:
        raise QuestGenerationError("The AI returned a response that did not match the quest format.") from exc
    except Exception as exc:
        raise QuestGenerationError("Quest generation is temporarily unavailable. Please try again.") from exc
