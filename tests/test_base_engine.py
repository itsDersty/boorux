import json
from collections.abc import Sequence
from datetime import date
from typing import ClassVar
from xml.etree import ElementTree as ET

import httpx
import pytest
from pydantic import BaseModel, TypeAdapter

from boorux.core.enums import Rating
from boorux.core.exceptions import (
    APIError,
    AuthenticationError,
    CloudflareChallengeError,
    NotFoundError,
    RateLimitError,
)
from boorux.engines.base import (
    BaseBooruEngine,
    _BasePostsResource,
    _get_adapter,
    _Requester,
)
from tests.conftest import make_mock_client


class SampleModel(BaseModel):
    id: int
    name: str


class MockEngine(BaseBooruEngine):
    rating_names: ClassVar = {Rating.GENERAL: "general"}


class MockPostsResource(_BasePostsResource):
    rating_names: ClassVar = {Rating.GENERAL: "general"}


@pytest.mark.parametrize(
    ("status_code", "headers", "expected_exc"),
    [
        (404, {}, NotFoundError),
        (429, {}, RateLimitError),
        (401, {}, AuthenticationError),
        (403, {}, AuthenticationError),
        (403, {"cf-mitigated": "challenge"}, CloudflareChallengeError),
        (500, {}, APIError),
    ],
)
async def test_base_engine_http_errors(
    status_code: int,
    headers: dict[str, str],
    expected_exc: type[Exception],
) -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, headers=headers)

    async with make_mock_client(handler) as http_client:
        engine = MockEngine(
            httpx_client=http_client,
            base_url="https://example.com",
        )
        with pytest.raises(expected_exc):
            await engine._requester.get("/posts.json")


def test_get_adapter_with_model():
    adapter = _get_adapter(SampleModel)

    assert isinstance(adapter, TypeAdapter)
    assert adapter.validate_python({"id": 1, "name": "Test"}) == SampleModel(
        id=1, name="Test"
    )


def test_engine_no_url_init():
    with pytest.raises(ValueError, match="base_url"):
        MockEngine()


def test_engine_build_tags():
    tags = MockPostsResource._build_tags(
        tags=["hakurei_reimu"],
        rating=Rating.GENERAL,
        metatags={
            "date": date(2026, 11, 22),
            "bool": True,
            "etc": "string",
            "empty": None,
        },
    )
    assert tags is not None
    tags_list: list[str] = tags.split(" ")

    assert "hakurei_reimu" in tags_list
    assert "rating:general" in tags_list
    assert "date:2026-11-22" in tags_list
    assert "bool:true" in tags_list
    assert "etc:string" in tags_list
    assert "empty:None" not in tags_list


def test_engine_clean_params():
    params = _Requester._clean_params({
        "normal": 1,
        "date": date(2026, 11, 22),
        "empty": None,
    })

    assert params["normal"] == 1
    assert params["date"] == "2026-11-22"
    assert "empty" not in params


async def test_engine_get():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == "https://example.com/posts.json?zero=0"
        return httpx.Response(200, content="okay")

    async with make_mock_client(handler) as http_client:
        engine = MockEngine(
            httpx_client=http_client,
            base_url="https://example.com",
        )

        resp = await engine._requester.get("/posts.json", params={"zero": 0})
        assert resp.text == "okay"


async def test_engine_get_json():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, content=SampleModel(id=9, name="cirno").model_dump_json()
        )

    async with make_mock_client(handler) as http_client:
        engine = MockEngine(
            httpx_client=http_client,
            base_url="https://example.com",
        )

        resp = await engine._requester.get_json("/posts.json", model=SampleModel)
        assert resp.id == 9
        assert resp.name == "cirno"


async def test_engine_get_json_without_model():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=json.dumps({"id": 9, "name": "cirno"}))

    async with make_mock_client(handler) as http_client:
        engine = MockEngine(
            httpx_client=http_client,
            base_url="https://example.com",
        )

        resp = await engine._requester.get_json("/posts.json")
        assert resp["id"] == 9
        assert resp["name"] == "cirno"


async def test_engine_get_json_none():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=None)

    async with make_mock_client(handler) as http_client:
        engine = MockEngine(
            httpx_client=http_client,
            base_url="https://example.com",
        )

        assert await engine._requester.get_json("/posts.json") is None
        assert (
            await engine._requester.get_json("/posts.json", model=Sequence[SampleModel])
            == []
        )
        with pytest.raises(NotFoundError):
            await engine._requester.get_json("/posts.json", model=SampleModel)


async def test_engine_aclose_owned_and_external_client() -> None:
    engine = BaseBooruEngine(base_url="https://example.com")
    assert not engine._requester.httpx_client.is_closed
    await engine.aclose()
    assert engine._requester.httpx_client.is_closed

    # NOTE: this code is reachable, ty is lying
    async with make_mock_client(lambda _: httpx.Response(200)) as http_client:
        async with BaseBooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        ) as ext_engine:
            await ext_engine.aclose()
            assert not http_client.is_closed
        assert not http_client.is_closed


def test_xml_to_dict() -> None:
    xml = ET.fromstring(
        """
        <root attr="yes">
            <id>1</id>
            <nested code="ok"><sub a="1" /></nested>
            <tag>first</tag>
            <tag>second</tag>
            <tag>third</tag>
        </root>
        """
    )

    assert _Requester._xml_to_dict(xml) == {
        "attr": "yes",
        "id": "1",
        "nested": {"code": "ok", "sub": {"a": "1"}},
        "tag": ["first", "second", "third"],
    }


async def test_engine_get_xml_without_model() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content='<root id="1" />')

    async with make_mock_client(handler) as http_client:
        engine = BaseBooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )
        root = await engine._requester.get_xml("/tags.xml")
        assert root is not None
        assert root.tag == "root"
        assert root.attrib == {"id": "1"}


async def test_engine_get_xml_with_models() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/item.xml":
            return httpx.Response(200, content='<item id="9" name="cirno" />')
        return httpx.Response(
            200,
            content='<items><item id="1" name="a" /><item id="2" name="b" /></items>',
        )

    async with make_mock_client(handler) as http_client:
        engine = BaseBooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        single = await engine._requester.get_xml("/item.xml", model=SampleModel)
        assert single == SampleModel(id=9, name="cirno")

        many = await engine._requester.get_xml(
            "/items.xml", model=Sequence[SampleModel]
        )
        assert many == [SampleModel(id=1, name="a"), SampleModel(id=2, name="b")]


async def test_engine_get_xml_empty() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"   \n")

    async with make_mock_client(handler) as http_client:
        engine = BaseBooruEngine(
            httpx_client=http_client, base_url="https://example.com"
        )

        assert await engine._requester.get_xml("/tags.xml") is None
        assert (
            await engine._requester.get_xml("/tags.xml", model=Sequence[SampleModel])
            == []
        )
        with pytest.raises(NotFoundError):
            await engine._requester.get_xml("/tags.xml", model=SampleModel)
