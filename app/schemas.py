"""Validated request and response models for RuneSmith."""
from pydantic import BaseModel, Field, field_validator, model_validator


REALMS = (
    "Enchanted Forest",
    "Ancient Ruins",
    "Frozen Wasteland",
    "Crystal Desert",
    "Underwater Kingdom",
    "Shadow Realm",
    "Floating Islands",
    "Dragon Citadel",
)
_REALM_ALIASES = {
    "forest": "Enchanted Forest",
    "woods": "Enchanted Forest",
    "ruins": "Ancient Ruins",
    "frozen wasteland": "Frozen Wasteland",
    "desert": "Crystal Desert",
    "crystal desert": "Crystal Desert",
    "underwater kingdom": "Underwater Kingdom",
    "shadow realm": "Shadow Realm",
    "floating islands": "Floating Islands",
    "dragon citadel": "Dragon Citadel",
    "enchanted forest": "Enchanted Forest",
    "ancient ruins": "Ancient Ruins",
}


def normalize_realm(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Both realm and challenge_tier are required.")
    normalized = value.strip().casefold()
    if normalized not in _REALM_ALIASES:
        raise ValueError(f"Invalid realm. Choose one of: {', '.join(REALMS)}.")
    return _REALM_ALIASES[normalized]


class QuestRequest(BaseModel):
    realm: str
    challenge_tier: int = Field(ge=1, le=5)

    @field_validator("realm", mode="before")
    @classmethod
    def normalize_realm(cls, value: str) -> str:
        return normalize_realm(value)


def _fallback_icon(value: object, fallback: str) -> str:
    if not isinstance(value, str) or not value.strip():
        return fallback
    return value.strip()[:8]


class QuestTask(BaseModel):
    title: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=3, max_length=500)
    action: str = Field(min_length=3, max_length=240)
    icon: str = Field(default="🗺️", min_length=1, max_length=8)

    @field_validator("icon", mode="before")
    @classmethod
    def safe_icon(cls, value: object) -> str:
        return _fallback_icon(value, "🗺️")


class QuestCharacter(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    personality: str = Field(min_length=2, max_length=160)
    role: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=3, max_length=400)
    icon: str = Field(default="🧙", min_length=1, max_length=8)
    affiliation: str | None = Field(default=None, max_length=100)

    @field_validator("icon", mode="before")
    @classmethod
    def safe_icon(cls, value: object) -> str:
        return _fallback_icon(value, "🧙")


class QuestElement(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=3, max_length=400)
    icon: str = Field(default="✨", min_length=1, max_length=8)

    @field_validator("icon", mode="before")
    @classmethod
    def safe_icon(cls, value: object) -> str:
        return _fallback_icon(value, "✨")


class QuestChallenge(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=3, max_length=400)
    threat: str = Field(min_length=3, max_length=240)
    icon: str = Field(default="⚠️", min_length=1, max_length=8)

    @field_validator("icon", mode="before")
    @classmethod
    def safe_icon(cls, value: object) -> str:
        return _fallback_icon(value, "⚠️")


class QuestReward(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=3, max_length=400)
    category: str | None = Field(default=None, max_length=80)
    icon: str = Field(default="🏆", min_length=1, max_length=8)

    @field_validator("icon", mode="before")
    @classmethod
    def safe_icon(cls, value: object) -> str:
        return _fallback_icon(value, "🏆")


class Quest(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    realm: str
    challenge_tier: int = Field(ge=1, le=5)
    difficulty: str
    story: str = Field(min_length=10, max_length=2000)
    main_objective: str = Field(min_length=10, max_length=600)
    tasks: list[QuestTask] = Field(min_length=3, max_length=6)
    characters: list[QuestCharacter] = Field(min_length=1, max_length=4)
    challenges: list[QuestChallenge] = Field(min_length=2, max_length=5)
    magical_elements: list[QuestElement] = Field(min_length=2, max_length=5)
    rewards: list[QuestReward] = Field(min_length=2, max_length=4)
    completion_criteria: str = Field(min_length=10, max_length=500)
    image_search_query: str = Field(min_length=5, max_length=200)

    @field_validator("tasks", mode="before")
    @classmethod
    def normalize_tasks(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        return [
            {"title": text[:80], "description": text, "action": text, "icon": "🗺️"}
            if isinstance(item, str) and (text := item.strip())
            else item
            for item in value
        ]

    @field_validator("characters", mode="before")
    @classmethod
    def normalize_characters(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        fallback_icons = ("🧙", "🛡️", "🧝", "🐉")
        return [
            {
                "name": text[:80],
                "personality": "Steadfast and resourceful",
                "role": "Quest companion",
                "description": text,
                "icon": fallback_icons[index % len(fallback_icons)],
            }
            if isinstance(item, str) and (text := item.strip())
            else item
            for index, item in enumerate(value)
        ]

    @field_validator("challenges", mode="before")
    @classmethod
    def normalize_challenges(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        return [
            {"name": text[:100], "description": text, "threat": text, "icon": "⚠️"}
            if isinstance(item, str) and (text := item.strip())
            else item
            for item in value
        ]

    @field_validator("magical_elements", mode="before")
    @classmethod
    def normalize_magical_elements(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        return [
            {"name": text[:100], "description": text, "icon": "✨"}
            if isinstance(item, str) and (text := item.strip())
            else item
            for item in value
        ]

    @field_validator("rewards", mode="before")
    @classmethod
    def normalize_rewards(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        return [
            {"name": text[:100], "description": text, "icon": "🏆"}
            if isinstance(item, str) and (text := item.strip())
            else item
            for item in value
        ]

    @model_validator(mode="after")
    def ensure_character_icons_are_distinct(self) -> "Quest":
        fallback_icons = ("🧙", "🛡️", "🧝", "🐉", "🗡️", "👑", "🧛", "🧚", "🧟", "🏹")
        used: set[str] = set()
        for character in self.characters:
            if character.icon in used:
                character.icon = next(icon for icon in fallback_icons if icon not in used)
            used.add(character.icon)
        return self


class QuestResponse(BaseModel):
    quest: Quest
    image: dict | None = None


class QuestHistoryResponse(BaseModel):
    quests: list[Quest]
    count: int
