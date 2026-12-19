"""Gemini-powered structured quest generation."""
import json

from google import genai
from google.genai import errors

from app.prompts import QUEST_SYSTEM_PROMPT, build_quest_prompt
from app.schemas import Quest
from app.settings import settings
from app.storage import get_last_quests


class QuestGenerationError(RuntimeError):
    """Raised when the model cannot produce a valid quest."""


def generate_quest(realm: str, tier: int) -> Quest:
    if not settings.gemini_api_key:
        raise QuestGenerationError(
            "Gemini API key is missing. Set GEMINI_API_KEY in your .env file."
        )

    recent_titles = [quest.title for quest in get_last_quests()]
    client = genai.Client(api_key=settings.gemini_api_key)

    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=build_quest_prompt(realm, tier, recent_titles),
            config={
                "system_instruction": QUEST_SYSTEM_PROMPT,
                "response_mime_type": "application/json",
                "temperature": 0.8,
            },
        )
        if not response.text:
            raise QuestGenerationError("The AI model returned an empty response.")

        data = json.loads(response.text)
        data["realm"] = realm
        data["challenge_tier"] = tier
        return Quest.model_validate(data)
    except QuestGenerationError:
        raise
    except (json.JSONDecodeError, ValueError) as exc:
        raise QuestGenerationError(
            "The AI returned a response that did not match the quest format."
        ) from exc
    except Exception as exc:
        raise QuestGenerationError(
            "Quest generation is temporarily unavailable. Please try again."
        ) from exc
