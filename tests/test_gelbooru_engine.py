from typing import Any

import httpx
import pytest

from boorux.core.enums import Rating, TagCategory
from boorux.core.exceptions import NotFoundError
from boorux.core.queries.gelbooru import GelbooruPostOrder
from boorux.engines import GelbooruEngine
from boorux.engines.gelbooru import GelbooruPostsResource, GelbooruTagsResource
from tests.conftest import make_mock_client


@pytest.mark.parametrize(
    argnames=("order", "expected"),
    argvalues=[(None, None), ("score", "score"), ("height_asc", "height:asc")],
)
def test_process_order(order: GelbooruPostOrder | None, expected: str | None) -> None:
    assert GelbooruPostsResource._process_order(order) == expected


@pytest.mark.parametrize(
    argnames=("text", "expected"),
    argvalues=[
        (None, None),
        ("tag", "%tag%"),
        ("*tag*", "%tag%"),
        ("*tag", "%tag"),
        ("%tag", "%tag"),
    ],
)
def test_process_wildcard(text: str | None, expected: str | None) -> None:
    assert GelbooruTagsResource._process_wildcard(text) == expected


async def test_post_list(gelbooru_posts_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "json": "1",
            "tags": "vocaloid sort:score",
            "limit": "3",
            "pid": "0",
        }
        return httpx.Response(200, json=gelbooru_posts_payload)

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        posts = await engine.posts.list(tags=["vocaloid"], order="score", limit=3)
        assert len(posts) == 3
        assert "hatsune_miku" in posts[0].tags
        assert posts[0].md5 == "38881dbb95e48a6a4dc7b982b7bb3c64"


async def test_post_get(gelbooru_post_payload: list[dict[str, Any]]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "json": "1",
            "id": "1175109",
        }
        return httpx.Response(200, json=gelbooru_post_payload)

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        post = await engine.posts.get(1175109)
        assert post.id == 1175109
        assert "bad_apple!!" in post.tags
        assert post.md5 == "386d1ddcb8df002fae314295c350488d"
        assert post.rating == Rating.GENERAL


async def test_post_get_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "json": "1",
            "id": "1175109",
        }
        return httpx.Response(200, content="")

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        with pytest.raises(NotFoundError):
            await engine.posts.get(1175109)


async def test_comment_list(gelbooru_comments_payload: bytes) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "comment",
            "q": "index",
            "post_id": "1175109",
        }
        return httpx.Response(200, content=gelbooru_comments_payload)

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        comments = await engine.comments.list(post_id=1175109)
        assert comments[0].id == 49137
        assert comments[0].post_id == 1175109
        assert (
            comments[1].body
            == ".......I'm literally speechless. XD ...Didn't expect this to be the whole video. "
        )


async def test_tag_list(gelbooru_tags_payload: bytes) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "name_pattern": "%reimu%",
        }
        return httpx.Response(200, content=gelbooru_tags_payload)

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tags = await engine.tags.list(name_matches="reimu")
        assert tags[0].id == 43235
        assert tags[-1].name == "hakurei_reimu"
        assert tags[-1].category == TagCategory.CHARACTER


async def test_tag_get(gelbooru_tag_payload: bytes) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "id": "496",
        }
        return httpx.Response(200, content=gelbooru_tag_payload)

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        tag = await engine.tags.get(496)
        assert tag.id == 496
        assert tag.name == "hakurei_reimu"
        assert tag.category == TagCategory.CHARACTER


async def test_tag_get_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "example.com"
        assert request.url.path == "/index.php"
        assert dict(request.url.params) == {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "id": "496",
        }
        return httpx.Response(200, content="")

    async with make_mock_client(handler) as http_client:
        engine = GelbooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        with pytest.raises(NotFoundError):
            await engine.tags.get(496)
