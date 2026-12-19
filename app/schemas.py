"""Validated request and response models for RuneSmith."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator


Realm = Literal[
    "Enchanted Forest",
    "Ancient Ruins",
    "Frozen Wasteland",
    "Crystal Desert",
    "Underwater Kingdom",
    "Shadow Realm",
    "Floating Islands",
    "Dragon Citadel",
]


class QuestRequest(BaseModel):
    realm: Realm
    challenge_tier: int = Field(ge=1, le=5)

    @field_validator("realm", mode="before")
    @classmethod
    def normalize_realm(cls, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Realm cannot be empty.")
        return value.strip()


class Quest(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    realm: str
    challenge_tier: int = Field(ge=1, le=5)
    difficulty: str
    story: str
    main_objective: str
    tasks: list[str] = Field(min_length=2, max_length=6)
    characters: list[str] = Field(min_length=1, max_length=5)
    challenges: list[str] = Field(min_length=1, max_length=5)
    magical_elements: list[str] = Field(min_length=1, max_length=5)
    rewards: list[str] = Field(min_length=1, max_length=5)
    completion_criteria: str
    image_search_query: str = Field(min_length=5, max_length=200)


class QuestResponse(BaseModel):
    quest: Quest
    image: dict | None = None


class QuestHistoryResponse(BaseModel):
    quests: list[Quest]
    count: int
