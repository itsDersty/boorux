from collections.abc import Sequence
from typing import Protocol, Unpack, runtime_checkable

from boorux.core.models.base import Comment, Pool, Post, Tag
from boorux.core.queries.base import CommentQuery, PoolQuery, PostQuery, TagQuery


@runtime_checkable
class SupportsPosts(Protocol):
    """Protocol for booru clients supporting post operations."""

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[Post]:
        """Fetch a sequence of posts matching the query.

        Args:
            **query: Query parameters matching `PostQuery`.

        Returns:
            A sequence of posts.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def post_get(self, post_id: int) -> Post:
        """Fetch a single post by its ID.

        Args:
            post_id: Unique identifier of the post.

        Returns:
            The requested post.

        Raises:
            NotFoundError: If the post is not found.
            APIError: If the server returns an error.
        """
        ...


@runtime_checkable
class SupportsComments(Protocol):
    """Protocol for booru clients supporting comment operations."""

    async def comment_list(self, **query: Unpack[CommentQuery]) -> Sequence[Comment]:
        """Fetch a sequence of comments matching the query.

        Args:
            **query: Query parameters matching `CommentQuery`.

        Returns:
            A sequence of comments.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    # NOTE: there's no comment_get because gelbooru engine doesn't support it.


@runtime_checkable
class SupportsTags(Protocol):
    """Protocol for booru clients supporting tag operations."""

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[Tag]:
        """Fetch a sequence of tags matching the query.

        Args:
            **query: Query parameters matching `TagQuery`.

        Returns:
            A sequence of tags.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def tag_get(self, tag_id: int) -> Tag:
        """Fetch a single tag by its ID.

        Args:
            tag_id: Unique identifier of the tag.

        Returns:
            The requested tag.

        Raises:
            NotFoundError: If the tag is not found.
            APIError: If the server returns an error.
        """
        ...


@runtime_checkable
class SupportsPools(Protocol):
    """Protocol for booru clients supporting pool operations."""

    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[Pool]:
        """Fetch a sequence of pools matching the query.

        Args:
            **query: Query parameters matching `PoolQuery`.

        Returns:
            A sequence of pools.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def pool_get(self, pool_id: int) -> Pool:
        """Fetch a single pool by its ID.

        Args:
            pool_id: Unique identifier of the pool.

        Returns:
            The requested pool.

        Raises:
            NotFoundError: If the pool is not found.
            APIError: If the server returns an error.
        """
        ...
