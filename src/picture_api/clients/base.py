from abc import ABC, abstractmethod
from typing import Unpack

from httpx import AsyncClient

from picture_api.core.models import (
    Comment,
    Post,
    Tag,
)
from picture_api.core.queries import (
    CommentQuery,
    PostQuery,
    TagQuery,
)


class BaseBooruClient(ABC):
    base_url: str

    def __init__(
        self, *, httpx_client: AsyncClient, base_url: str | None = None
    ) -> None:
        resolved_url = base_url or getattr(type(self), "base_url", None)
        if not resolved_url:
            raise ValueError(
                "base_url must be provided either on the class or in __init__"
            )

        self.httpx_client = httpx_client
        self.base_url = resolved_url.rstrip("/")

    @abstractmethod
    async def post_list(self, **query: Unpack[PostQuery]) -> list[Post]: ...

    @abstractmethod
    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]: ...

    @abstractmethod
    async def tag_list(self, **query: Unpack[TagQuery]) -> list[Tag]: ...
