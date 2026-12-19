"""Pixabay image search with local caching and graceful fallback."""
from __future__ import annotations
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlparse
import requests
from app.settings import settings

CACHE_DIR = Path("assets/image_cache")
MANIFEST = CACHE_DIR / "pixabay_cache.json"
CACHE_SECONDS = 24 * 60 * 60
PIXABAY_ENDPOINT = "https://pixabay.com/api/"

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
    """Find and locally cache one Pixabay image; return None on any failure."""
    if not settings.pixabay_api_key or not query or not query.strip():
        return None
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache = _read_cache()
        key = hashlib.sha256(query.lower().strip().encode()).hexdigest()
        cached = cache.get(key)
        if isinstance(cached, dict) and time.time() - cached.get("cached_at", 0) < CACHE_SECONDS:
            filename = cached.get("filename", "")
            if filename and (CACHE_DIR / filename).is_file():
                return {k: v for k, v in cached.items() if k != "cached_at"}
        response = requests.get(PIXABAY_ENDPOINT, params={
            "key": settings.pixabay_api_key, "q": query, "image_type": "photo",
            "orientation": "horizontal", "safesearch": "true", "per_page": 5,
        }, timeout=12)
        response.raise_for_status()
        payload = response.json()
        hits = payload.get("hits", []) if isinstance(payload, dict) else []
        if not hits:
            return None
        hit = hits[0]
        image_url = hit.get("largeImageURL")
        if not image_url or urlparse(image_url).scheme != "https":
            return None
        image_response = requests.get(image_url, timeout=15)
        image_response.raise_for_status()
        content_type = image_response.headers.get("Content-Type", "")
        extension = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}.get(content_type.split(";")[0].lower())
        if not extension or len(image_response.content) > 8 * 1024 * 1024:
            return None
        filename = f"{key}{extension}"
        (CACHE_DIR / filename).write_bytes(image_response.content)
        result = {"filename": filename, "local_url": f"/realm-images/{filename}",
                  "photographer": hit.get("user", "Pixabay contributor"),
                  "source_url": hit.get("pageURL", "https://pixabay.com/"),
                  "search_query": query}
        cache[key] = {**result, "cached_at": time.time()}
        _write_cache(cache)
        return result
    except (requests.RequestException, ValueError, TypeError, OSError, KeyError):
        return None
