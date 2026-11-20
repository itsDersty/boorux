from collections.abc import Sequence
from typing import Protocol, Unpack, runtime_checkable

from boorux.core.models.base import Comment, Pool, Post, Tag
from boorux.core.queries.base import CommentQuery, PoolQuery, PostQuery, TagQuery


@runtime_checkable
class SupportsPosts(Protocol):
    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[Post]: ...
    async def post_get(self, post_id: int) -> Post: ...


@runtime_checkable
class SupportsComments(Protocol):
    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[Comment]: ...

    # NOTE: there's no comment_get because gelbooru engine doesn't support it.


@runtime_checkable
class SupportsTags(Protocol):
    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[Tag]: ...
    async def tag_get(self, tag_id: int) -> Tag: ...


@runtime_checkable
class SupportsPools(Protocol):
    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[Pool]: ...
    async def pool_get(self, pool_id: int) -> Pool: ...
