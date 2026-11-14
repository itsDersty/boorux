from abc import ABC, abstractmethod
from typing import ClassVar, Unpack

from httpx import AsyncClient

from picture_api.core.enums import Rating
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
    rating_names: ClassVar[dict[Rating, str]]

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

    def _build_tags(
        self, *, tags: list[str] | None = None, rating: Rating | None = None
    ) -> str:
        tags = tags.copy() if tags else []
        if rating:
            tags.append(f"rating:{self.rating_names[rating]}")

        return " ".join(tags)

    @abstractmethod
    async def post_list(self, **query: Unpack[PostQuery]) -> list[Post]: ...

    @abstractmethod
    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]: ...

    @abstractmethod
    async def tag_list(self, **query: Unpack[TagQuery]) -> list[Tag]: ...
