from typing import Any

import httpx
import pytest

from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.engines import MoebooruEngine
from tests.conftest import make_mock_client


# TODO: Tests should check values too i guess?
async def test_post_get(moebooru_post_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/post.json"
        assert request.url.params.get("tags") == "id:264576"
        return httpx.Response(200, json=moebooru_post_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        post = await engine.post_get(264576)
        assert post.id == 264576
        assert post.md5 == "380fb7311d25e7c243e2e89811d17e31"
        assert post.rating == Rating.GENERAL


async def test_post_get_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/post.json"
        assert request.url.params.get("tags") == "id:1000"
        return httpx.Response(200, content="[]")

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        with pytest.raises(NotFoundError):
            await engine.post_get(1000)


async def test_pool_get(moebooru_pool_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/pool/show.json"
        assert request.url.params.get("id") == "17"
        assert request.url.params.get("page") == "2"
        return httpx.Response(200, json=moebooru_pool_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        pool = await engine.pool_get(17, page=2)
        assert pool.id == 17
        assert pool.name == "Touhou_(Hyakkiyokou)"
        assert pool.post_count == 14
        assert pool.posts[0].md5 == "d9c859f6f4fb8fa06acfb0e28c478314"
        assert pool.post_ids[0] == 18930
