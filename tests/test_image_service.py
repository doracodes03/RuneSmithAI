"""SerpAPI Google Images tests using mocked HTTP responses only."""
from unittest.mock import Mock

import pytest
import requests

from app import image_service


class FakeResponse:
    def __init__(self, *, payload=None, content=b"", content_type="application/json"):
        self._payload = payload
        self.content = content
        self.headers = {"Content-Type": content_type}

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


@pytest.fixture
def isolated_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(image_service, "CACHE_DIR", tmp_path / "image_cache")
    monkeypatch.setattr(image_service, "MANIFEST", tmp_path / "image_cache" / "cache.json")
    monkeypatch.setattr(image_service.settings, "serpapi_api_key", "test-key")
    return tmp_path / "image_cache"


def test_missing_serpapi_key_skips_network(monkeypatch):
    get = Mock()
    monkeypatch.setattr(image_service.settings, "serpapi_api_key", "")
    monkeypatch.setattr(image_service.requests, "get", get)

    assert image_service.find_realm_image("misty forest") is None
    get.assert_not_called()


def test_empty_search_results_return_none(isolated_cache, monkeypatch):
    get = Mock(return_value=FakeResponse(payload={"images_results": []}))
    monkeypatch.setattr(image_service.requests, "get", get)

    assert image_service.find_realm_image("misty forest") is None
    get.assert_called_once()
    assert get.call_args.args[0] == image_service.SERPAPI_ENDPOINT
    assert get.call_args.kwargs["params"] == {
        "engine": "google_images",
        "q": "misty forest",
        "api_key": "test-key",
        "safe": "active",
    }


@pytest.mark.parametrize("payload", [None, [], {"images_results": None}, {"images_results": [None]}, {"images_results": ["bad"]}])
def test_malformed_serpapi_payload_returns_none(isolated_cache, monkeypatch, payload):
    get = Mock(return_value=FakeResponse(payload=payload))
    monkeypatch.setattr(image_service.requests, "get", get)

    assert image_service.find_realm_image("misty forest") is None


def test_invalid_image_url_returns_none(isolated_cache, monkeypatch):
    get = Mock(return_value=FakeResponse(payload={"images_results": [{"original": "http://example.test/image.jpg"}]}))
    monkeypatch.setattr(image_service.requests, "get", get)

    assert image_service.find_realm_image("misty forest") is None
    get.assert_called_once()


def test_network_timeout_returns_none(isolated_cache, monkeypatch):
    get = Mock(side_effect=requests.Timeout("timed out"))
    monkeypatch.setattr(image_service.requests, "get", get)

    assert image_service.find_realm_image("misty forest") is None


def test_image_is_downloaded_and_reused_from_cache(isolated_cache, monkeypatch):
    search = FakeResponse(payload={"images_results": [{
        "original": "https://images.example.test/forest.jpg",
        "link": "https://example.test/fantasy-forest",
        "source": "Example fantasy art",
    }]})
    image = FakeResponse(content=b"fake jpeg", content_type="image/jpeg")
    get = Mock(side_effect=[search, image])
    monkeypatch.setattr(image_service.requests, "get", get)

    result = image_service.find_realm_image("misty forest")
    assert result is not None
    assert result["source_name"] == "Example fantasy art"
    assert result["source_url"] == "https://example.test/fantasy-forest"
    assert (isolated_cache / result["filename"]).read_bytes() == b"fake jpeg"
    assert get.call_count == 2

    cached_result = image_service.find_realm_image("misty forest")
    assert cached_result == result
    assert get.call_count == 2


def test_tries_next_result_when_first_image_download_fails(isolated_cache, monkeypatch):
    search = FakeResponse(payload={"images_results": [
        {"original": "https://blocked.example.test/image.jpg", "source": "Blocked source"},
        {
            "original": "https://images.example.test/forest.jpg",
            "link": "https://example.test/forest",
            "source": "Working source",
        },
    ]})
    image = FakeResponse(content=b"working image", content_type="image/jpeg")
    get = Mock(side_effect=[search, requests.Timeout("host timed out"), image])
    monkeypatch.setattr(image_service.requests, "get", get)

    result = image_service.find_realm_image("fantasy forest RPG environment")

    assert result is not None
    assert result["source_name"] == "Working source"
    assert get.call_count == 3


def test_tries_thumbnail_when_original_is_not_an_image(isolated_cache, monkeypatch):
    search = FakeResponse(payload={"images_results": [{
        "original": "https://images.example.test/blocked.jpg",
        "thumbnail": "https://images.example.test/thumbnail.jpg",
        "source": "Example source",
    }]})
    not_an_image = FakeResponse(content=b"not an image", content_type="text/html")
    thumbnail = FakeResponse(content=b"thumbnail", content_type="image/jpeg")
    get = Mock(side_effect=[search, not_an_image, thumbnail])
    monkeypatch.setattr(image_service.requests, "get", get)

    result = image_service.find_realm_image("fantasy forest RPG environment")

    assert result is not None
    assert result["source_name"] == "Example source"
    assert get.call_count == 3


def test_cache_write_error_returns_none(isolated_cache, monkeypatch):
    responses = [
        FakeResponse(payload={"images_results": [{"original": "https://images.example.test/forest.jpg"}]}),
        FakeResponse(content=b"fake jpeg", content_type="image/jpeg"),
    ]
    monkeypatch.setattr(image_service.requests, "get", Mock(side_effect=responses))
    monkeypatch.setattr(image_service, "_write_cache", Mock(side_effect=OSError("read-only cache")))

    assert image_service.find_realm_image("misty forest") is None
