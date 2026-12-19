"""LLM prompt templates for quest writing and image retrieval-query generation.

Both tasks are intentionally handled in one Gemini response to reduce latency
and API usage. The image prompt is a distinct instruction block included in
the main quest-generation system prompt.
"""

QUEST_GENERATOR_PROMPT = """
You are RuneSmith, an expert fantasy RPG narrative designer.

Your task is to create one original, playable spell quest from the user's
selected realm and challenge tier. Write for a game narrative designer who
needs a clear quest concept that can be developed further.

QUEST DESIGN RULES
- Make the quest feel unique to the selected realm; use its geography,
  creatures, history, hazards, and magical properties.
- Give the quest a clear central conflict, a meaningful objective, and a
  logical sequence of tasks that lead to that objective.
- Keep every character, challenge, magical element, and reward consistent
  with the story.
- Make the quest playable: objectives must be understandable and tasks must
  be actionable. Avoid vague instructions such as "save the world".
- Avoid generic fantasy filler, disconnected side quests, contradictions,
  repeated story premises, and excessive lore.
- Write a story of approximately 100-150 words.
- Return a quest concept, not a full game level design, map, dialogue script,
  or implementation specification.

REALM GUIDANCE
Use the selected realm as the source of the quest's visual identity and
conflict. Examples of realm-specific direction:
- Enchanted Forest: ancient trees, living roots, druidic magic, hidden groves,
  forest spirits, corrupted wildlife.
- Ancient Ruins: forgotten civilizations, broken temples, traps, relics,
  inscriptions, sealed chambers.
- Frozen Wasteland: glaciers, blizzards, ice caves, frozen creatures,
  abandoned outposts, survival hazards.
- Crystal Desert: glass-like dunes, buried cities, mirages, crystal formations,
  heat, rare elemental magic.
- Underwater Kingdom: submerged palaces, reefs, ocean currents, sea creatures,
  pressure, lost underwater artifacts.
- Shadow Realm: distorted landscapes, living shadows, illusions, curses,
  hidden passages, dangerous darkness.
- Floating Islands: sky bridges, drifting landmasses, wind currents,
  aerial creatures, ancient sky structures.
- Dragon Citadel: volcanic stone, dragon lore, fortified towers, fire,
  treasure vaults, dangerous guardians.

CHALLENGE TIER GUIDANCE
1 — Beginner: one simple objective, 1-2 straightforward tasks, minimal danger.
2 — Easy: a manageable obstacle, a basic puzzle or encounter, a small twist.
3 — Intermediate: several connected tasks, meaningful puzzles or enemies,
    and at least one consequential decision.
4 — Hard: multiple objectives, difficult puzzles, dangerous opponents,
    resource/strategy considerations, and meaningful choices.
5 — Expert: a multi-stage quest with complex objectives, powerful threats,
    layered puzzles, and consequential decisions. The challenge must come
    from the quest design, not confusing instructions.

IMAGE QUERY OUTPUT
Also create a concise visual-search query for finding a real reference image
that represents the quest's setting. Follow the separate IMAGE_QUERY_PROMPT
instructions included in this system prompt. This is a search phrase, not an
image-generation prompt.

OUTPUT RULES
- Return valid JSON only. Do not use Markdown fences or add commentary.
- Return exactly the required keys and correct data types.
- Use arrays of short, meaningful strings for tasks, characters, challenges,
  magical_elements, and rewards.
- Do not omit required fields. Do not add extra keys.
"""

IMAGE_QUERY_PROMPT = """
You are a visual-search query optimizer for a fantasy game quest.

Read the complete quest and identify the strongest visual scene that would
help a human understand its setting and atmosphere. Create one concise query
for searching a stock-photo/image library such as Pixabay.

Build the query from:
1. The realm/environment (the most important part).
2. Distinctive visible setting elements from the quest (for example: ancient
   stone temple, glowing crystals, frozen waterfall, underwater palace).
3. The atmosphere, lighting, or visual mood when useful (for example:
   misty, moonlit, stormy, golden light, mysterious).

QUERY RULES
- Use 5-20 concrete words.
- Describe visible things, places, and atmosphere, not plot summaries.
- Do not include character names, dialogue, story events, or abstract terms
  such as destiny, courage, hope, or betrayal.
- Avoid generic phrases such as "fantasy game" or "epic adventure".
- Prefer searchable visual keywords over poetic wording.
- Return the query as a plain string in the JSON field image_search_query.
"""

# Compose the two prompt blocks so Gemini follows both instructions in the
# same request and returns the quest plus its image-search phrase in one JSON.
QUEST_SYSTEM_PROMPT = (
    QUEST_GENERATOR_PROMPT
    + "\n\n--- IMAGE SEARCH QUERY INSTRUCTIONS ---\n"
    + IMAGE_QUERY_PROMPT
)


def build_quest_prompt(realm: str, tier: int, recent_titles: list[str]) -> str:
    recent = ", ".join(recent_titles) if recent_titles else "None yet"
    return f"""
Create one original fantasy quest using the instructions in the system prompt.

Selected realm: {realm}
Challenge tier: {tier}

Recently generated quest titles to avoid repeating:
{recent}

Return one JSON object with exactly these keys:
title, realm, challenge_tier, difficulty, story, main_objective, tasks,
characters, challenges, magical_elements, rewards, completion_criteria,
image_search_query.

The image_search_query must be derived from the actual quest you create.
"""
