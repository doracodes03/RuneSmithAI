"""Google Images search through SerpAPI with local caching and fallback."""
from __future__ import annotations
import hashlib
import json
import logging
import time
from pathlib import Path
from urllib.parse import urlparse
import requests
from app.settings import settings

logger = logging.getLogger(__name__)
CACHE_DIR = Path("assets/image_cache")
MANIFEST = CACHE_DIR / "serpapi_cache.json"
CACHE_SECONDS = 24 * 60 * 60
SERPAPI_ENDPOINT = "https://serpapi.com/search.json"

def _read_cache() -> dict:
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}

def _write_cache(data: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(data, indent=2), encoding="utf-8")

def find_realm_image(query: str) -> dict | None:
    """Find and cache a Google Images result; return None on any failure."""
    if not settings.serpapi_api_key:
        logger.warning("SERPAPI_API_KEY is not configured; skipping image search.")
        return None
    if not query or not query.strip():
        return None
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache = _read_cache()
        key = hashlib.sha256(f"serpapi:{query.lower().strip()}".encode()).hexdigest()
        cached = cache.get(key)
        if isinstance(cached, dict) and time.time() - cached.get("cached_at", 0) < CACHE_SECONDS:
            filename = cached.get("filename", "")
            if filename and (CACHE_DIR / filename).is_file():
                return {k: v for k, v in cached.items() if k != "cached_at"}
        response = requests.get(SERPAPI_ENDPOINT, params={
            "engine": "google_images", "q": query, "api_key": settings.serpapi_api_key,
            "safe": "active",
        }, timeout=20)
        response.raise_for_status()
        payload = response.json()
        results = payload.get("images_results") if isinstance(payload, dict) else None
        if not isinstance(results, list) or not results:
            logger.info("SerpAPI returned no Google Images results.")
            return None
        for hit in (item for item in results[:3] if isinstance(item, dict)):
            image_urls = []
            for candidate in (hit.get("original"), hit.get("thumbnail")):
                if isinstance(candidate, str) and candidate not in image_urls:
                    image_urls.append(candidate)
            for image_url in image_urls:
                try:
                    if urlparse(image_url).scheme != "https":
                        continue
                    image_response = requests.get(image_url, timeout=10)
                    image_response.raise_for_status()
                except (requests.RequestException, ValueError):
                    continue
                content_type = image_response.headers.get("Content-Type", "")
                extension = {
                    "image/jpeg": ".jpg",
                    "image/png": ".png",
                    "image/webp": ".webp",
                }.get(content_type.split(";")[0].lower())
                if not extension or len(image_response.content) > 8 * 1024 * 1024:
                    continue
                filename = f"{key}{extension}"
                (CACHE_DIR / filename).write_bytes(image_response.content)
                result = {
                    "filename": filename,
                    "local_url": f"/realm-images/{filename}",
                    "source_name": hit.get("source", "Google Images result"),
                    "source_url": hit.get("link", "https://images.google.com/"),
                    "search_query": query,
                }
                cache[key] = {**result, "cached_at": time.time()}
                _write_cache(cache)
                return result
        logger.info("Google Images results contained no downloadable image.")
        return None
    except (requests.RequestException, ValueError, TypeError, OSError, KeyError) as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        status_message = f", HTTP {status}" if status else ""
        logger.warning(
            "SerpAPI image retrieval failed (%s%s); returning quest without artwork.",
            type(exc).__name__,
            status_message,
        )
        return None
