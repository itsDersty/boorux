from collections.abc import Sequence
from typing import Protocol, Unpack, runtime_checkable

from picture_api.core.models.base import Comment, Pool, Post, Tag
from picture_api.core.queries.base import CommentQuery, PoolQuery, PostQuery, TagQuery


@runtime_checkable
class SupportsPosts(Protocol):
    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[Post]: ...

    # TODO: i think not all post support engines able to implement post_get?


@runtime_checkable
class SupportsComments(Protocol):
    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[Comment]: ...

    # TODO: add comment_get when all engines will support it


@runtime_checkable
class SupportsTags(Protocol):
    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[Tag]: ...

    # TODO: add tag_get when all engines will support it


@runtime_checkable
class SupportsPools(Protocol):
    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[Pool]: ...
    async def pool_get(self, pool_id: int) -> Pool: ...
