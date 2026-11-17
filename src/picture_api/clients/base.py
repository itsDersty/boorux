from abc import ABC, abstractmethod
from collections.abc import Sequence
from types import TracebackType
from typing import Any, ClassVar, Self, Unpack

from httpx import AsyncClient

from picture_api.core.enums import Rating
from picture_api.core.models.base import (
    Comment,
    Post,
    Tag,
)
from picture_api.core.queries.base import (
    CommentQuery,
    PostQuery,
    TagQuery,
)


class BaseBooruClient(ABC):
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
            headers={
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
            },
            # FINALLYYYY I GOT RID OF 304s. All i needed is http2 and my browser's user-agent. idk how long it would work but let's find out
            # upd: nah, but with another headers its fine i guess? I think it will stop working after some time again. I tried httpx-curl-cffi before but it didn't worked
            # TODO: upd2: I noticed that danbooru api requires custom header for api
            # Clients should identify themselves with a unique User-Agent
            # header that contains your user ID, for example YourBotName/1.0 (user #id),
            # where id is your Danbooru user ID.
            # Don't impersonate browsers or use the default header
            # of your library.
            # TODO: but anyway my headers still works. I probably will change them later?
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

    def _clean_params(self, params: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in params.items() if v is not None}

    @abstractmethod
    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[Post]: ...

    @abstractmethod
    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[Comment]: ...

    @abstractmethod
    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[Tag]: ...
