import typing
from collections.abc import Sequence
from datetime import date
from functools import cache
from types import TracebackType
from typing import Any, ClassVar, Self, overload
from xml.etree import ElementTree as ET
from xml.etree.ElementTree import Element

from httpx import AsyncClient, Response
from pydantic import BaseModel, TypeAdapter

from boorux.core.enums import Rating

MOCK_BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:160.0) Gecko/20100101 Firefox/160.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Priority": "u=0, i",
}

CORRECT_HEADER = {"User-Agent": "BooruX/0.1 (user #...)"}


@cache
def _get_adapter[T](model_type: type[T]) -> TypeAdapter[T]:
    return TypeAdapter(model_type)


def _xml_to_dict(element: Element) -> dict[str, Any]:
    data: dict[str, Any] = dict(element.attrib)
    for child in element:
        if len(child) == 0 and not child.attrib:
            value: Any = child.text
        else:
            value = _xml_to_dict(child)

        if child.tag in data:
            existing = data[child.tag]
            if isinstance(existing, list):
                existing.append(value)
            else:
                data[child.tag] = [existing, value]
        else:
            data[child.tag] = value
    return data


class BaseBooruEngine:
    base_url: str
    rating_names: ClassVar[dict[Rating, str]]

    def __init__(
        self, *, httpx_client: AsyncClient | None = None, base_url: str | None = None
    ) -> None:
        resolved_url = base_url or getattr(type(self), "base_url", None)
        if not resolved_url:
            raise ValueError(
                "base_url must be provided either on the class or in __init__"
            )

        self.base_url = resolved_url.rstrip("/")

        self._owns_client = httpx_client is None
        self.httpx_client = httpx_client or AsyncClient(
            http2=True,
            headers=MOCK_BROWSER_HEADERS,  # TODO: let's try out correct header
            # FINALLYYYY I GOT RID OF 304s. All i needed is http2 and my browser's user-agent. idk how long it would work but let's find out
            # upd: nah, but with another headers its fine i guess? I think it will stop working after some time again. I tried httpx-curl-cffi before but it didn't worked
            # upd2: I noticed that danbooru api requires custom header for api
            # Clients should identify themselves with a unique User-Agent
            # header that contains your user ID, for example YourBotName/1.0 (user #id),
            # where id is your Danbooru user ID.
            # Don't impersonate browsers or use the default header
            # of your library.
            # NOTE: but anyway my headers still works. I probably will change them later?
        )

    async def __aenter__(self) -> Self:
        if self._owns_client:
            await self.httpx_client.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._owns_client:
            await self.httpx_client.__aexit__(exc_type, exc_val, exc_tb)

    async def aclose(self) -> None:
        if self._owns_client:
            await self.httpx_client.aclose()

    def _build_tags(
        self, *, tags: list[str] | None = None, rating: Rating | None = None
    ) -> str:
        tags = tags.copy() if tags else []
        if rating:
            tags.append(f"rating:{self.rating_names[rating]}")

        return " ".join(tags)

    @staticmethod
    def _clean_params(params: dict[str, Any]) -> dict[str, Any]:
        cleaned: dict[str, Any] = {}
        for k, v in params.items():
            if v is None:
                continue
            cleaned[k] = v.isoformat() if isinstance(v, date) else v
        return cleaned

    async def _get(self, url: str, *, params: dict[str, Any] | None = None) -> Response:
        if not url.startswith(("https://", "http://")):
            url = self.base_url + url
        if params:
            params: dict[str, Any] = self._clean_params(params)

        response = await self.httpx_client.get(url, params=params)
        response.raise_for_status()
        return response

    @overload
    async def _get_json[T: BaseModel | Sequence[BaseModel]](
        self, url: str, *, params: dict[str, Any] | None = None, model: type[T]
    ) -> T: ...

    @overload
    async def _get_json(
        self, url: str, *, params: dict[str, Any] | None = None
    ) -> Any: ...

    async def _get_json[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T] | None = None,
    ) -> Any:
        response = await self._get(url, params=params)
        if not response.content:
            if not model:
                return None

            origin = typing.get_origin(model)
            if origin and issubclass(origin, Sequence):
                return []
            raise ValueError(f"Empty response for expected model {model}")

        if model:
            adapter: TypeAdapter[T] = _get_adapter(model)
            return adapter.validate_json(response.content)
        return response.json()

    @overload
    async def _get_xml[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T],
    ) -> T: ...

    @overload
    async def _get_xml(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
    ) -> Element | None: ...

    async def _get_xml[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T] | None = None,
    ) -> Any:
        response = await self._get(url, params=params)
        origin = typing.get_origin(model) if model else None
        is_sequence = origin is not None and issubclass(origin, Sequence)

        if not response.content.strip():
            if model is None:
                return None
            if is_sequence:
                return []
            raise ValueError(f"Empty response for expected model {model}")

        root = ET.fromstring(response.content)
        if model is None:
            return root

        payload: Any = (
            [_xml_to_dict(child) for child in root]
            if is_sequence
            else _xml_to_dict(root)
        )
        adapter: TypeAdapter[T] = _get_adapter(model)
        return adapter.validate_python(payload)
