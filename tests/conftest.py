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
def danbooru_post_payload() -> dict[str, Any]:
    return json.loads(load_fixture("danbooru_post.json"))


@pytest.fixture
def moebooru_post_payload() -> dict[str, Any]:
    return json.loads(load_fixture("moebooru_post.json"))[0]


@pytest.fixture
def moebooru_pool_payload() -> dict[str, Any]:
    return json.loads(load_fixture("moebooru_pool.json"))
