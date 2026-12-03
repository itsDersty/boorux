from typing import Any

import httpx
import pytest

from boorux.core.enums import Rating, TagCategory
from boorux.core.exceptions import NotFoundError
from boorux.engines import MoebooruEngine
from tests.conftest import make_mock_client


async def test_post_list(moebooru_posts_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/post.json"
        assert dict(request.url.params) == {
            "tags": "forest rating:safe order:score",
            "limit": "2",
        }
        return httpx.Response(200, json=moebooru_posts_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        posts = await engine.posts.list(
            tags=["forest"], rating=Rating.GENERAL, order="score", limit=2
        )
        assert len(posts) == 2
        assert posts[0].rating == Rating.GENERAL
        assert posts[0].md5 == "a2d3421bcc112549ac215475cfbb4fbd"


async def test_post_get(moebooru_post_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/post.json"
        assert dict(request.url.params) == {"tags": "id:264576"}
        return httpx.Response(200, json=moebooru_post_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        post = await engine.posts.get(264576)
        assert post.id == 264576
        assert post.md5 == "380fb7311d25e7c243e2e89811d17e31"
        assert post.rating == Rating.GENERAL


async def test_post_get_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/post.json"
        assert dict(request.url.params) == {"tags": "id:1000"}
        return httpx.Response(200, content="[]")

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        with pytest.raises(NotFoundError):
            await engine.posts.get(1000)


async def test_comment_list(moebooru_comments_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/comment.json"
        assert dict(request.url.params) == {
            "post_id": "1",
        }
        return httpx.Response(200, json=moebooru_comments_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        comments = await engine.comments.list(post_id=1)
        assert comments[0].id == 173559
        assert comments[0].post_id == 1


async def test_comment_get(moebooru_comment_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/comment/show.json"
        assert dict(request.url.params) == {"id": "1001"}
        return httpx.Response(200, json=moebooru_comment_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        comment = await engine.comments.get(1001)
        assert comment.id == 1001
        assert comment.post_id == 45005
        assert comment.body == "xD"


async def test_tag_list(moebooru_tags_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/tag.json"
        assert dict(request.url.params) == {
            # https://konachan.com/tag.json?name=reimu&order=count
            "name": "reimu",
            "order": "count",
        }
        return httpx.Response(200, json=moebooru_tags_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tags = await engine.tags.list(name_matches="reimu", order="count")
        assert tags[0].name == "hakurei_reimu"
        assert tags[0].category == TagCategory.CHARACTER
        assert tags[0].post_count >= tags[1].post_count >= tags[2].post_count


async def test_tag_get(moebooru_tag_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/tag.json"
        assert dict(request.url.params) == {"id": "30"}
        return httpx.Response(200, json=moebooru_tag_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tag = await engine.tags.get(30)
        assert tag.id == 30
        assert tag.name == "hakurei_reimu"
        assert tag.category == TagCategory.CHARACTER


async def test_tag_get_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/tag.json"
        assert dict(request.url.params) == {"id": "30"}
        return httpx.Response(200, content="[]")

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        with pytest.raises(NotFoundError):
            await engine.tags.get(30)


async def test_pool_list(moebooru_pools_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/pool.json"
        assert dict(request.url.params) == {"query": "ipod"}
        return httpx.Response(200, json=moebooru_pools_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        pools = await engine.pools.list(name_contains="ipod")
        assert pools[0].id == 88
        assert pools[0].name == "iPod_ad"
        assert pools[0].post_count == 212


async def test_pool_get(moebooru_pool_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/pool/show.json"
        assert dict(request.url.params) == {"id": "17", "page": "2"}
        return httpx.Response(200, json=moebooru_pool_payload)

    async with make_mock_client(handler) as http_client:
        engine = MoebooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        pool = await engine.pools.get(17, page=2)
        assert pool.id == 17
        assert pool.name == "Touhou_(Hyakkiyokou)"
        assert pool.post_count == 14
        assert pool.posts[0].md5 == "d9c859f6f4fb8fa06acfb0e28c478314"
        assert pool.post_ids[0] == 18930
