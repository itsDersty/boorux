import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(filename: str) -> bytes:
    """Read raw fixture bytes from tests/fixtures/."""
    return (FIXTURES_DIR / filename).read_bytes()


def make_mock_client(
    handler: Callable[[httpx.Request], httpx.Response],
) -> httpx.AsyncClient:
    """Create an httpx.AsyncClient backed by MockTransport."""
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


@pytest.fixture
def danbooru_posts_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("danbooru_posts.json"))


@pytest.fixture
def danbooru_post_payload() -> dict[str, Any]:
    return json.loads(load_fixture("danbooru_post.json"))


@pytest.fixture
def danbooru_comments_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("danbooru_comments.json"))


@pytest.fixture
def danbooru_comment_payload() -> dict[str, Any]:
    return json.loads(load_fixture("danbooru_comment.json"))


@pytest.fixture
def danbooru_tags_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("danbooru_tags.json"))


@pytest.fixture
def danbooru_tag_payload() -> dict[str, Any]:
    return json.loads(load_fixture("danbooru_tag.json"))


@pytest.fixture
def danbooru_pools_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("danbooru_pools.json"))


@pytest.fixture
def danbooru_pool_payload() -> dict[str, Any]:
    return json.loads(load_fixture("danbooru_pool.json"))


@pytest.fixture
def moebooru_posts_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("moebooru_posts.json"))


@pytest.fixture
def moebooru_post_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("moebooru_post.json"))


@pytest.fixture
def moebooru_comments_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("moebooru_comments.json"))


@pytest.fixture
def moebooru_comment_payload() -> dict[str, Any]:
    return json.loads(load_fixture("moebooru_comment.json"))


@pytest.fixture
def moebooru_tags_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("moebooru_tags.json"))


@pytest.fixture
def moebooru_tag_payload() -> dict[str, Any]:
    return json.loads(load_fixture("moebooru_tag.json"))


@pytest.fixture
def moebooru_pools_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("moebooru_pools.json"))


@pytest.fixture
def moebooru_pool_payload() -> dict[str, Any]:
    return json.loads(load_fixture("moebooru_pool.json"))


@pytest.fixture
def gelbooru_posts_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("gelbooru_posts.json"))


@pytest.fixture
def gelbooru_post_payload() -> list[dict[str, Any]]:
    return json.loads(load_fixture("gelbooru_post.json"))


# TODO: just return load_ficutre without json.loads() everywheree


@pytest.fixture
def gelbooru_comments_payload() -> bytes:
    return load_fixture("gelbooru_comments.xml")


@pytest.fixture
def gelbooru_tags_payload() -> bytes:
    return load_fixture("gelbooru_tags.xml")


@pytest.fixture
def gelbooru_tag_payload() -> bytes:
    return load_fixture("gelbooru_tag.xml")
