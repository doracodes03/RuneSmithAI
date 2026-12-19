# RuneSmith

AI-powered fantasy quest generator built with FastAPI, Gemini, Pixabay, and Streamlit.

## Planned features

- Generate structured fantasy quests from a supported realm and challenge tier (1–5).
- Return quests through a REST API.
- Store the five most recently generated quests in memory.
- Create an image-search query from the quest's visual setting and retrieve a relevant image from Pixabay.
- Provide a simple Streamlit interface.

## Tech stack

- Python 3.11+
- FastAPI and Pydantic
- Google Gemini (via the `google-genai` SDK)
- Pixabay API
- Streamlit
- Pytest

## Project status

Initial scaffold. Quest generation, image retrieval, frontend, and tests will be implemented incrementally.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your API keys.
4. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

5. Open the interactive API docs at http://127.0.0.1:8000/docs.

## Environment variables

- `GEMINI_API_KEY`: Google AI API key.
- `PIXABAY_API_KEY`: Pixabay API key.

Never commit your real `.env` file or API keys.

## Assignment constraints

Supported realms are defined in the API schema and validated before generation. Challenge tier must be an integer from 1 to 5. Quest history is in-memory and resets when the API process restarts.

## AI usage

Gemini is intended to generate the structured quest and its concise visual-search query. Pixabay is used to retrieve an existing image; it does not generate images. AI-generated output will be validated before it is returned by the API.
