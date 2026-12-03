from typing import Any

import httpx

from boorux.core.enums import Rating
from boorux.engines import DanbooruEngine
from tests.conftest import make_mock_client


async def test_post_list(danbooru_posts_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/posts.json"
        assert (
            dict(request.url.params)
            == {
                "tags": "scenery rating:sensitive",
                "page": "a1000",
                "limit": "5",
            }
            or request.url.params.get("page") == "b1000"
        )
        return httpx.Response(200, json=danbooru_posts_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        posts = await engine.posts.list(
            tags=["scenery"], after_id=1000, rating=Rating.SENSITIVE, limit=5
        )
        assert len(posts) == 5
        assert posts[0].rating == Rating.SENSITIVE
        assert posts[0].md5 == "3c4716abf8651b2c8d72c7b86809f772"

        await engine.posts.list(before_id=1000)


async def test_post_get(danbooru_post_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/posts/12370421.json"
        return httpx.Response(200, json=danbooru_post_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        post = await engine.posts.get(12370421)
        assert post.id == 12370421
        assert post.md5 == "9fb11051c59601310604c721e25bdaf5"
        assert post.rating == Rating.GENERAL


async def test_comment_list(danbooru_comments_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/comments.json"
        assert dict(request.url.params) == {
            "group_by": "comment",
            "search[post_id]": "999999",
            "limit": "5",
        }
        return httpx.Response(200, json=danbooru_comments_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        comments = await engine.comments.list(post_id=999999, limit=5)
        assert len(comments) == 5
        assert comments[0].id == 2547813
        assert not comments[0].is_deleted


async def test_comment_get(danbooru_comment_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/comments/2460924.json"
        return httpx.Response(200, json=danbooru_comment_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        comment = await engine.comments.get(2460924)
        assert comment.id == 2460924
        assert comment.post_id == 999999
        assert comment.body == "pst 999999, 99 pj, 499 votes lamao"


async def test_tag_list(danbooru_tags_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/tags.json"
        assert dict(request.url.params) == {
            # search[name_matches]=*_reimu&limit=5&search[order]=count
            "search[name_matches]": "*_reimu",
            "search[order]": "count",
            "limit": "5",
        }
        return httpx.Response(200, json=danbooru_tags_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tags = await engine.tags.list(name_matches="*_reimu", limit=5, order="count")
        assert len(tags) == 5
        assert tags[0].name == "hakurei_reimu"
        assert tags[0].words == ["hakurei", "reimu"]
        assert tags[0].post_count >= tags[1].post_count >= tags[2].post_count


async def test_tag_get(danbooru_tag_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/tags/12239.json"
        return httpx.Response(200, json=danbooru_tag_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tag = await engine.tags.get(12239)
        assert tag.id == 12239
        assert tag.name == "hakurei_reimu"
        assert tag.words == ["hakurei", "reimu"]


async def test_pool_list(danbooru_pools_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/pools.json"
        assert (
            dict(request.url.params)
            == {
                "search[name_contains]": "yuyuko",
                "limit": "1",
                "page": "2",  # i don't really want to include sexual content, so only one pool alright?
            }
        )
        return httpx.Response(200, json=danbooru_pools_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        pools = await engine.pools.list(name_contains="yuyuko", limit=1, page=2)
        assert len(pools) == 1
        assert pools[0].id == 4587
        assert pools[0].name == "Touhou_-_Cannibal_Yuyuko"
        assert pools[0].post_count == 51


async def test_pool_get(danbooru_pool_payload: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/pools/29879.json"
        return httpx.Response(200, json=danbooru_pool_payload)

    async with make_mock_client(handler) as http_client:
        engine = DanbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        pool = await engine.pools.get(29879)
        assert pool.id == 29879
        assert pool.is_active
        assert pool.post_count == len(pool.post_ids)
