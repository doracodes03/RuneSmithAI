# RuneSmith — AI-Powered Spell Quest Generator

RuneSmith creates structured fantasy quests from a selected realm and challenge tier. It exposes a FastAPI backend and a Streamlit interface.

## Features

- Generate a quest using Google Gemini.
- Validate realm against a predefined allowlist and challenge tier from 1 to 5.
- Return structured quest details: story, objective, tasks, characters, challenges, magical elements, rewards, and completion criteria.
- Generate an image-search query as part of the same LLM response.
- Search Pixabay for a relevant image, download it locally, and cache it for 24 hours.
- Keep the five most recently generated quests in in-memory storage.
- Display useful API errors and return quests even when Pixabay or local image caching fails.

## Tech stack

Python 3.11+, FastAPI, Pydantic, Google Gemini (google-genai), Pixabay API, Streamlit, Requests, and Pytest.

## Project structure

    app/
      main.py             # FastAPI routes
      generator.py        # Gemini integration and output validation
      prompts.py          # Quest-generation prompt
      schemas.py          # Request/response validation
      settings.py         # Environment configuration
      storage.py          # Last-five in-memory history
      image_service.py    # Pixabay search and local image cache
    frontend/
      ui.py               # Streamlit interface
    tests/
      test_api.py         # API validation, image fallback, and last-five history
      test_generator.py   # Mocked Gemini tests; no real API key required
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
       PIXABAY_API_KEY=your_pixabay_api_key
       GEMINI_MODEL=gemini-2.5-flash

   The Gemini key is required for quest generation. Pixabay is optional; quests still generate without it, but no quest image will be shown.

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

Returns a structured quest and an optional locally cached Pixabay image reference.

Supported realms: Enchanted Forest, Ancient Ruins, Frozen Wasteland, Crystal Desert, Underwater Kingdom, Shadow Realm, Floating Islands, and Dragon Citadel.

Challenge tiers: 1 (Beginner), 2 (Easy), 3 (Intermediate), 4 (Hard), and 5 (Expert).

### GET /last-quests

Returns up to five stored quest objects, newest first. History is held in memory and resets when the API process restarts.

## Run tests

    pytest -q

Tests cover health, invalid realm/tier validation, mocked Gemini generation and invalid output, image-service failure isolation, and last-five history ordering. Tests do not call external APIs or require real API keys.

## Image attribution and caching

Images are retrieved from Pixabay, downloaded to the local assets/image_cache/ directory, and served by the FastAPI application. The UI links to the Pixabay source page and displays the contributor name when available. Search results are cached for 24 hours. Review and follow Pixabay's current API terms before deployment.

## Security

- Keep API keys in .env; never commit secrets.
- .env and downloaded image cache files are excluded by .gitignore.
- .env.example contains placeholders only.
- If an API key was ever committed, revoke and rotate it; deleting it in a later commit does not remove it from Git history.
- Input is validated before calling the model.
- Generated JSON is validated against the Pydantic quest schema before it is stored or returned.
- Image retrieval has timeouts, content-type checks, and a file-size limit.

## Prompt engineering

Prompt templates are maintained in `app/prompts.py`:

- `QUEST_GENERATOR_PROMPT` defines the role of an expert fantasy RPG narrative designer, realm-specific world-building guidance, tier 1-5 difficulty expectations, quest structure, playability, consistency, and the JSON-only output contract. It asks for a story of approximately 100-150 words.
- `IMAGE_QUERY_PROMPT` instructs the model to inspect the generated quest and produce a 5-20-word visual-search phrase. The query focuses on visible environment details, distinctive setting elements, atmosphere, and lighting. It excludes character names, plot summaries, and abstract concepts.
- `QUEST_SYSTEM_PROMPT` combines both instruction blocks. Gemini returns the quest and its `image_search_query` in one structured response, avoiding a second LLM call. Pixabay then uses that text query to retrieve a matching reference image.

The prompt includes recent quest titles to encourage variation. This reduces obvious repetition but cannot guarantee uniqueness. Pydantic validation is still applied to the model output.

## AI usage

Google Gemini generates the quest narrative and a concise visual-search query in one structured JSON response. The prompt defines the model's role, realm and difficulty constraints, required quest fields, and quality expectations. Pydantic validates the returned structure; prompt instructions alone are not treated as validation.

Pixabay is used only to retrieve an existing image matching the generated visual query. It does not generate images. The application stores only the five latest quests in memory.

AI-generated content may vary between runs. The prompt includes recent quest titles to encourage variety, but does not guarantee mathematical uniqueness. Review generated content before using it in a published game.
