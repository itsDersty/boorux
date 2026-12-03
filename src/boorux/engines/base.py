import typing
from collections.abc import Generator, Sequence
from datetime import date
from functools import cache
from http import HTTPStatus
from importlib.metadata import PackageNotFoundError, version
from types import TracebackType
from typing import Any, ClassVar, Self, overload
from xml.etree import ElementTree as ET
from xml.etree.ElementTree import Element

import httpx
from httpx import AsyncClient, Response
from pydantic import BaseModel, TypeAdapter

from boorux.core.auth import BaseAuth
from boorux.core.enums import Rating
from boorux.core.exceptions import (
    APIError,
    AuthenticationError,
    CloudflareChallengeError,
    NotFoundError,
    RateLimitError,
)

try:
    _VERSION = version("boorux")
except PackageNotFoundError:
    _VERSION = "unknown"

_DEFAULT_HEADERS = {
    "User-Agent": f"BooruX/{_VERSION} (https://github.com/itsDersty/boorux)"
}


@cache
def _get_adapter[T](model_type: type[T]) -> TypeAdapter[T]:
    return TypeAdapter(model_type)


class _QueryAuth(httpx.Auth):
    def __init__(self, params: dict[str, Any]) -> None:
        self._params = {k: str(v) for k, v in params.items()}

    def auth_flow(
        self, request: httpx.Request
    ) -> Generator[httpx.Request, httpx.Response, None]:
        request.url = request.url.copy_merge_params(self._params)
        yield request


class _Requester:
    def __init__(
        self,
        *,
        httpx_client: AsyncClient | None = None,
        base_url: str,
        auth: httpx.Auth | None,
    ) -> None:
        self.base_url = base_url

        self._owns_client = httpx_client is None
        self.httpx_client = httpx_client or AsyncClient(
            http2=True,
            headers=_DEFAULT_HEADERS,
        )
        self.auth = auth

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
        """Close the underlying HTTP client session if owned by this instance."""
        if self._owns_client:
            await self.httpx_client.aclose()

    @staticmethod
    def _clean_params(params: dict[str, Any]) -> dict[str, Any]:
        cleaned: dict[str, Any] = {}
        for k, v in params.items():
            if v is None:
                continue
            cleaned[k] = v.strftime("%Y-%m-%d") if isinstance(v, date) else v
        return cleaned

    @classmethod
    def _xml_to_dict(cls, element: Element) -> dict[str, Any]:
        data: dict[str, Any] = dict(element.attrib)
        for child in element:
            if len(child) == 0 and not child.attrib:
                value: Any = child.text
            else:
                value = cls._xml_to_dict(child)

            if child.tag in data:
                existing = data[child.tag]
                if isinstance(existing, list):
                    existing.append(value)
                else:
                    data[child.tag] = [existing, value]
            else:
                data[child.tag] = value
        return data

    async def get(self, url: str, *, params: dict[str, Any] | None = None) -> Response:
        if not url.startswith(("https://", "http://")):
            url = self.base_url + url
        if params:
            params: dict[str, Any] = self._clean_params(params)

        response = await self.httpx_client.get(url, params=params, auth=self.auth)

        if response.headers.get("cf-mitigated") == "challenge":
            # cloudflare captcha page
            raise CloudflareChallengeError(
                status_code=response.status_code, url=str(response.url)
            )

        if not response.is_success:
            match response.status_code:
                case HTTPStatus.NOT_FOUND:
                    raise NotFoundError(f"404 Not Found: {response.url}")
                case HTTPStatus.TOO_MANY_REQUESTS:
                    raise RateLimitError(
                        status_code=response.status_code, url=str(response.url)
                    )
                case HTTPStatus.UNAUTHORIZED | HTTPStatus.FORBIDDEN:
                    raise AuthenticationError(
                        status_code=response.status_code, url=str(response.url)
                    )
                case _:
                    raise APIError(
                        status_code=response.status_code, url=str(response.url)
                    )

        return response

    @overload
    async def get_json[T: BaseModel | Sequence[BaseModel]](
        self, url: str, *, params: dict[str, Any] | None = None, model: type[T]
    ) -> T: ...

    @overload
    async def get_json(
        self, url: str, *, params: dict[str, Any] | None = None
    ) -> Any: ...

    async def get_json[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T] | None = None,
    ) -> Any:
        response = await self.get(url, params=params)
        if not response.content:
            if not model:
                return None

            origin = typing.get_origin(model)
            if origin and issubclass(origin, Sequence):
                return []
            raise NotFoundError(f"Empty response for expected model {model}")

        if model:
            adapter: TypeAdapter[T] = _get_adapter(model)
            return adapter.validate_json(response.content)
        return response.json()

    @overload
    async def get_xml[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T],
    ) -> T: ...

    @overload
    async def get_xml(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
    ) -> Element | None: ...

    async def get_xml[T: BaseModel | Sequence[BaseModel]](
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        model: type[T] | None = None,
    ) -> Any:
        response = await self.get(url, params=params)
        origin = typing.get_origin(model) if model else None
        is_sequence = origin is not None and issubclass(origin, Sequence)

        if not response.content.strip():
            if model is None:
                return None
            if is_sequence:
                return []
            raise NotFoundError(f"Empty response for expected model {model}")

        root = ET.fromstring(response.content)
        if model is None:
            return root

        payload: Any = (
            [self._xml_to_dict(child) for child in root]
            if is_sequence
            else self._xml_to_dict(root)
        )
        adapter: TypeAdapter[T] = _get_adapter(model)
        return adapter.validate_python(payload)


class _BaseResource:  # ruff: ignore[class-as-data-structure]
    """TODO: Add docstring."""

    def __init__(self, requester: _Requester) -> None:
        self._req = requester


class _BasePostsResource(_BaseResource):
    rating_names: ClassVar[dict[Rating, str]]
    """Mapping of unified `Rating` enum members to engine-specific string tokens."""

    @classmethod
    def _build_tags(
        cls,
        *,
        tags: list[str] | None = None,
        rating: Rating | None = None,
        metatags: dict[str, Any] | None = None,
    ) -> str | None:
        result = tags.copy() if tags else []
        if rating:
            result.append(f"rating:{cls.rating_names[rating]}")

        if metatags:
            for key, value in metatags.items():
                if value is None:
                    continue
                if isinstance(value, date):
                    formatted = value.strftime("%Y-%m-%d")
                elif isinstance(value, bool):
                    formatted = str(value).lower()  # True to true; False to false
                else:
                    formatted = str(value)
                result.append(f"{key}:{formatted}")

        return " ".join(result) or None


class BaseBooruEngine[AuthT: BaseAuth]:
    """Base class for all booru API client engines.

    Provides HTTP transport management via `httpx.AsyncClient`, response parsing
    and model validation via Pydantic, tag formatting, and unified error mapping.

    When used as an async context manager (`async with`), the engine automatically
    manages the lifecycle of its internal HTTP client. If an existing `httpx_client`
    is passed in, the engine will borrow it without closing it on context exit.

    Args:
        httpx_client: Optional external `httpx.AsyncClient` instance to use for
            HTTP requests. If `None`, a new HTTP/2-enabled client is created.
        base_url: Base URL of the booru site. If omitted, falls back to the
            `base_url` attribute defined on the subclass.

    Raises:
        ValueError: If `base_url` is neither provided as an argument nor defined
            on the class.
    """

    base_url: str
    """Base URL of the target booru service."""

    def __init__(
        self,
        *,
        httpx_client: AsyncClient | None = None,
        base_url: str | None = None,  # TODO: add headers and cookies args
        auth: AuthT | None = None,
    ) -> None:
        resolved_url = base_url or getattr(type(self), "base_url", None)
        if not resolved_url:
            raise ValueError(
                "base_url must be provided either on the class or in __init__"
            )
        resolved_url = resolved_url.rstrip("/")

        self.base_url = resolved_url
        self._requester = _Requester(
            httpx_client=httpx_client,
            base_url=resolved_url,
            auth=self._resolve_auth(auth) if auth else None,
        )

    async def __aenter__(self) -> Self:
        await self._requester.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self._requester.__aexit__(exc_type, exc_val, exc_tb)

    async def aclose(self) -> None:
        """Close the underlying HTTP client session if owned by this instance."""
        await self._requester.aclose()

    @classmethod
    def _resolve_auth(
        cls,
        auth: AuthT,
    ) -> httpx.Auth:
        raise NotImplementedError
