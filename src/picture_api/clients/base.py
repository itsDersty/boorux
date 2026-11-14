from abc import ABC, abstractmethod
from typing import Unpack

from httpx import AsyncClient

from picture_api.core.models import (
    Comment,
    Pool,
    PoolDetail,
    Post,
    Tag,
)
from picture_api.core.queries import (
    CommentQuery,
    PoolDetailQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)


class BaseBooruClient(ABC):
    def __init__(self, *, base_url: str, httpx_client: AsyncClient) -> None:
        self.base_url = base_url
        self.httpx_client = httpx_client

    @abstractmethod
    async def post_list(self, **query: Unpack[PostQuery]) -> list[Post]: ...

    @abstractmethod
    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]: ...

    @abstractmethod
    async def tag_list(self, **query: Unpack[TagQuery]) -> list[Tag]: ...


class BaseMoebooruClient(BaseBooruClient):
    @abstractmethod
    async def pool_list(self, **query: Unpack[PoolQuery]) -> list[Pool]: ...

    @abstractmethod
    async def pool_get(self, **query: Unpack[PoolDetailQuery]) -> PoolDetail: ...
