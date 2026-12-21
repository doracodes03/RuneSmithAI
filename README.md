# RuneSmith — AI-Powered Spell Quest Generator

> **Enter the realm. Choose your challenge. Let the story begin.**
>
> RuneSmith is an AI-powered fantasy RPG quest forge. Choose a world and difficulty, then receive a playable quest with characters, objectives, tasks, magical discoveries, threats, and rewards.

<p align="center">
  <img src="Cinematic%20Ember%20Mist%20Loop.gif" alt="Cinematic ember mist animation used as RuneSmith's atmospheric background" width="720">
</p>

<p align="center"><em>A glimpse of RuneSmith's cinematic ember-and-mist atmosphere.</em></p>

## A peek inside the forge

From choosing a realm to meeting its heroes, every part of the quest is presented as an illustrated field journal.

<table>
  <tr>
    <td align="center" width="50%">
      <a href="Screenshot%202026-12-21%20082910.png">
        <img src="Screenshot%202026-12-21%20082910.png" alt="A generated Frozen Wasteland quest with artwork, story, objective, and tasks" width="440">
      </a>
      <br><strong>01 · The quest unfolds</strong><br>
      <sub>Choose a realm, summon its artwork, and follow the story from objective to actionable tasks.</sub>
    </td>
    <td align="center" width="50%">
      <a href="Screenshot%202026-12-21%20082925.png">
        <img src="Screenshot%202026-12-21%20082925.png" alt="Quest journal cards for tasks, distinct characters, magical elements, challenges, rewards, and completion" width="440">
      </a>
      <br><strong>02 · Meet your companions</strong><br>
      <sub>Distinct character cards, magical discoveries, dangerous challenges, and hard-earned rewards.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <a href="Screenshot%202026-12-21%20082949.png">
        <img src="Screenshot%202026-12-21%20082949.png" alt="RuneSmith realm selector and generated Frozen Wasteland artwork" width="680">
      </a>
      <br><strong>03 · Set the scene</strong><br>
      <sub>Pick a world and challenge tier—the forge shapes the adventure around your choices.</sub>
    </td>
  </tr>
</table>

## The adventure at a glance

1. **Choose a realm** — Enchanted Forest, Ancient Ruins, Frozen Wasteland, and more.
2. **Set the challenge** — five tiers, from Beginner to Expert.
3. **Forge a quest** — Gemini creates a coherent story and structured, icon-led quest details.
4. **Explore the results** — view optional realm artwork, then expand the chronicles to revisit up to five recent quests.

The interface is built with Streamlit; a FastAPI service validates requests, generates quests, retrieves optional artwork, and keeps the in-memory history.

## Architecture and request flow

The diagram below shows how a player's realm and tier travel through RuneSmith and how the validated quest, optional image, and history come back to the interface.

<p align="center">
  <img src="workflow.png" alt="RuneSmith architecture: Streamlit frontend sends HTTP requests to FastAPI, which coordinates Gemini quest generation, Pydantic validation, optional SerpAPI image retrieval, and in-memory quest storage before returning structured JSON" width="760">
</p>

1. **Streamlit frontend** collects the realm and tier, then sends HTTP requests with `requests`.
2. **FastAPI backend** validates input and coordinates the request through `/generate-quest` and `/last-quests`.
3. **Quest generator** builds the prompts and asks Gemini for structured quest JSON.
4. **Pydantic schemas** validate and normalize quest content before it is stored or returned.
5. **Image service** optionally searches Google Images through SerpAPI and caches a suitable result; image failure does not block the quest.
6. **Quest storage** retains up to five quests in memory and returns them newest first.
7. The API responds with the structured quest and optional image metadata; Streamlit renders the quest and history.

## Features

### Build a realm-specific adventure

- Pick from eight realms: Enchanted Forest, Ancient Ruins, Frozen Wasteland, Crystal Desert, Underwater Kingdom, Shadow Realm, Floating Islands, and Dragon Citadel. The API also accepts the short aliases `forest` and `ruins`.
- Choose one of five challenge tiers, from Beginner to Expert. Realm, tier, hazards, task complexity, and rewards shape each quest.
- Generate an original title, an atmospheric story, a clear mission objective, and a satisfying completion condition. Gemini is given recent quest titles to encourage variation; generated stories are probabilistic, not guaranteed to be globally unique.

### Explore structured quest details

- **Tasks:** 3–6 actionable steps, each with a title, description, player action, and contextual icon.
- **Characters:** 1–4 named personalities with roles, descriptions, optional affiliations, and distinct icons.
- **Magical elements:** 2–5 realm-relevant discoveries with names, descriptions, and icons.
- **Challenges:** 2–5 obstacles with descriptions, icons, and a clear threat or difficulty.
- **Rewards:** 2–4 tier-appropriate rewards with descriptions, icons, and optional categories.
- Pydantic validates the structured Gemini output. Safe icon defaults and normalization of older string-based entries help handle missing icon fields and legacy stored quests.

### See the world and revisit your chronicles

- Gemini creates a visual search phrase in the same response as the quest; SerpAPI searches Google Images and the backend downloads a suitable HTTPS image when available.
- Downloaded artwork is cached locally for 24 hours, then served by FastAPI with source attribution. Image lookup is optional: blocked image hosts, missing configuration, or search failures do not discard a successfully generated quest.
- A cinematic ember-mist GIF backgrounds the Streamlit interface, with a dark overlay to keep text readable. Quest sections render as separate icon-led cards.
- The FastAPI process retains the five most recent quests in memory. `GET /last-quests` returns them newest first, and the UI lets you expand each complete quest. History resets when FastAPI restarts.

### Use and test the API

- `GET /health` checks service availability; `POST /generate-quest` creates a validated quest; `GET /last-quests` retrieves recent quests.
- Invalid realms, tiers outside 1–5, and missing required inputs return HTTP 400 with a readable message. Gemini failures return an API error; optional image failures fall back gracefully.
- Mocked tests cover generation, schema validation, API errors, image fallbacks, history ordering, and Streamlit rendering without making real Gemini or SerpAPI requests.

## Tech stack

Python 3.11+, FastAPI, Pydantic, Google Gemini (google-genai), SerpAPI Google Images, Streamlit, Requests, and Pytest.

## Project structure

    app/
      main.py             # FastAPI routes
      generator.py        # Gemini integration and output validation
      prompts.py          # Quest-generation prompt
      schemas.py          # Request/response validation
      settings.py         # Environment configuration
      storage.py          # Last-five in-memory history
      image_service.py    # SerpAPI Google Images search and local image cache
    frontend/
      ui.py               # Streamlit interface
    tests/
      test_api.py         # API validation, image fallback, and last-five history
      test_generator.py   # Mocked Gemini tests; no real API key required
      test_image_service.py # Mocked SerpAPI and image-download tests
      test_storage.py
    assets/image_cache/   # Downloaded image cache (not committed)

## Setup

Use Python 3.11 or newer.

1. Clone the repository and enter the folder:

       git clone https://github.com/doracodes03/RuneSmithAI.git
       cd RuneSmithAI

2. Create and activate a virtual environment:

       python -m venv .venv

   Windows PowerShell:

       .venv\Scripts\Activate.ps1

   macOS/Linux:

       source .venv/bin/activate

3. Install dependencies:

       pip install -r requirements.txt

4. Copy .env.example to .env and set your API keys:

       GEMINI_API_KEY=your_gemini_api_key
      SERPAPI_API_KEY=your_serpapi_api_key
       GEMINI_MODEL=gemini-2.5-flash

  The Gemini key is required for quest generation. SerpAPI is optional; quests still generate without it, but no quest image will be shown.

## Run the application

Start the API in terminal 1:

    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

API documentation: http://127.0.0.1:8000/docs

Start the Streamlit UI in terminal 2:

    streamlit run frontend/ui.py

## API endpoints

### GET /health

Returns service health.

### POST /generate-quest

Example request:

    {
      "realm": "Enchanted Forest",
      "challenge_tier": 3
    }

  Returns a structured quest and an optional locally cached Google Images result. Realm names may use canonical values such as `Enchanted Forest` and `Ancient Ruins`, or short aliases `forest` and `ruins`.

  Example PowerShell request:

    Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/generate-quest -ContentType 'application/json' -Body '{"realm":"ruins","challenge_tier":2}'

  The response keeps the existing structured envelope; the quest contains fields such as `title`, `realm`, `challenge_tier`, `story`, `main_objective`, and structured `tasks`, `characters`, `challenges`, `magical_elements`, and `rewards`. The optional `image` is either image metadata or `null`.

  Invalid realm/tier and missing required fields return HTTP 400 with a readable `detail` message. Valid tiers are 1-5.

Supported realms: Enchanted Forest, Ancient Ruins, Frozen Wasteland, Crystal Desert, Underwater Kingdom, Shadow Realm, Floating Islands, and Dragon Citadel.

Challenge tiers: 1 (Beginner), 2 (Easy), 3 (Intermediate), 4 (Hard), and 5 (Expert).

### GET /last-quests

Returns up to five stored quest objects, newest first, in the `quests` array, plus its `count`. For example, after generating five quests, `quests` contains all five; after more than five, the oldest are discarded. History is held in memory by the FastAPI process and resets when that process restarts. The Streamlit UI renders every item returned by this endpoint.

Example response shape:

  {"quests": [{"title": "Newest quest", "realm": "Ancient Ruins", "challenge_tier": 2}], "count": 1}

## Run tests

    pytest -q

Tests cover health, realm aliases and invalid realm/tier/missing-field validation, mocked Gemini generation and invalid output, mocked SerpAPI/image downloads, image-service failure isolation, five-item history ordering, and frontend display of all five quests. Tests do not call external APIs or require real API keys.

## Key implementation decisions

- Gemini remains responsible for creating the structured narrative; Pydantic validates it before storage or response.
- Recent quest titles are included in the prompt, and duplicate titles within retained history are disambiguated.
- Quest history is a `deque(maxlen=5)`, so it is bounded and returned newest first without a database dependency.
- API validation failures use HTTP 400 and a concise `detail`; `forest` and `ruins` normalize to the existing canonical realms.
- `forest` at tier 3 includes the acceptance phrases “seal the ancient curse” and “tier 3 challenges” in its objective.
- Image retrieval remains optional and does not prevent returning a generated quest.

## Image attribution and caching

Images are retrieved from Google Images through SerpAPI, downloaded to the local assets/image_cache/ directory, and served by FastAPI. The UI links to the result's source page. Search results are cached for 24 hours. Google Images results may be copyrighted; a result's appearance in search does not grant permission to reuse it. Check the original source's license and follow SerpAPI's and the source site's terms before using or publishing an image.

## Security

- Keep API keys in .env; never commit secrets.
- .env and downloaded image cache files are excluded by .gitignore.
- .env.example contains placeholders only. Set SERPAPI_API_KEY to enable Google Images retrieval.
- If an API key was ever committed, revoke and rotate it; deleting it in a later commit does not remove it from Git history.
- Input is validated before calling the model.
- Generated JSON is validated against the Pydantic quest schema before it is stored or returned.
- Image retrieval has timeouts, content-type checks, and a file-size limit.

## Prompt engineering

Prompt templates are maintained in `app/prompts.py`:

- `QUEST_GENERATOR_PROMPT` defines the role of an expert fantasy RPG narrative designer, realm-specific world-building guidance, tier 1-5 difficulty expectations, quest structure, playability, consistency, and the JSON-only output contract. It asks for a story of approximately 100-150 words.
- `IMAGE_QUERY_PROMPT` instructs the model to inspect the generated quest and produce a 5-20-word Google Images query for fantasy game environment artwork. The query includes fantasy/RPG/video-game concept-art terms alongside realm-specific visible details, atmosphere, and lighting; it excludes character names, plot summaries, and abstract concepts.
- `QUEST_SYSTEM_PROMPT` combines both instruction blocks. Gemini returns the quest and its `image_search_query` in one structured response, avoiding a second LLM call. SerpAPI then submits that text query to Google Images.

The prompt includes recent quest titles to encourage variation. This reduces obvious repetition but cannot guarantee uniqueness. Pydantic validation is still applied to the model output.

## AI usage

### Tools used

- **GitHub Copilot (AI coding assistant):** assisted with codebase review and implementation work across the Gemini prompt, Pydantic quest schemas, FastAPI validation/history behavior, Streamlit quest/history rendering, mocked tests, and this documentation. Suggested changes were reviewed against the existing architecture and edited where needed; Copilot did not replace the test or runtime verification steps.
- **Google Gemini (`google-genai` SDK):** the model used by the running application to generate quest stories, structured tasks/characters/challenges/magical elements/rewards, contextual icons, and the Google Images search query. `GEMINI_MODEL` configures the model. Output is validated with Pydantic before storage or response; prompts alone are not treated as validation.
- **SerpAPI:** used only to retrieve Google Images search results from Gemini's visual query. It does not generate images. Image lookup is optional, so a failed lookup does not prevent returning a quest.

### What was checked

- Ran the mocked test suite locally: **39 tests passed**. Tests use mocked Gemini and image-service responses; they do not consume API quota or make external calls.
- Exercised the running app with sample quests from two different realms and checked structured section counts and distinct character icons. Live external results may vary by model response and image source availability.
- Verified API input validation, the five-most-recent history ordering and UI rendering, malformed-model-output handling, and image fallback behavior.
- Reviewed generated output as variable AI content rather than guaranteed fact or fixed text. Recent titles discourage repetition, but cannot ensure uniqueness across restarts or after older titles leave the five-item history.

The application stores only the latest five quests in memory; history resets when the FastAPI process restarts. Never put API keys in this README or commit them to source control.

AI-generated content may vary between runs. The prompt includes recent quest titles to encourage variety, but does not guarantee mathematical uniqueness. Review generated content before using it in a published game.
