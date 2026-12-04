from collections.abc import Sequence
from typing import ClassVar, Protocol, Unpack, runtime_checkable

from boorux.core.enums import Rating
from boorux.core.models.base import Comment, Pool, Post, Tag
from boorux.core.queries.base import CommentQuery, PoolQuery, PostQuery, TagQuery


class _ClosedPostQuery(PostQuery, closed=True): ...


class _ClosedCommentQuery(CommentQuery, closed=True): ...


class _ClosedTagQuery(TagQuery, closed=True): ...


class _ClosedPoolQuery(PoolQuery, closed=True): ...


@runtime_checkable
class PostsResource(Protocol):
    """Protocol for posts resources."""

    rating_names: ClassVar[dict[Rating, str]]

    async def list(self, **query: Unpack[_ClosedPostQuery]) -> Sequence[Post]:
        """Fetch a sequence of posts matching the query.

        Args:
            **query: Query parameters matching `PostQuery`.

        Returns:
            A sequence of posts.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def get(self, post_id: int) -> Post:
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
class CommentsResource(Protocol):
    """Protocol for comments resources."""

    async def list(self, **query: Unpack[_ClosedCommentQuery]) -> Sequence[Comment]:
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
class TagsResource(Protocol):
    """Protocol for tags resources."""

    async def list(self, **query: Unpack[_ClosedTagQuery]) -> Sequence[Tag]:
        """Fetch a sequence of tags matching the query.

        Args:
            **query: Query parameters matching `TagQuery`.

        Returns:
            A sequence of tags.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def get(self, tag_id: int) -> Tag:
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


class PoolsResource(Protocol):
    """Protocol for pools resources."""

    async def list(self, **query: Unpack[_ClosedPoolQuery]) -> Sequence[Pool]:
        """Fetch a sequence of pools matching the query.

        Args:
            **query: Query parameters matching `PoolQuery`.

        Returns:
            A sequence of pools.

        Raises:
            APIError: If the server returns an error.
        """
        ...

    async def get(self, pool_id: int) -> Pool:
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


@runtime_checkable
class SupportsPosts(Protocol):
    """Protocol for booru clients supporting post operations."""

    @property
    def posts(self) -> PostsResource:
        """Resource for searching and retrieving posts."""


@runtime_checkable
class SupportsComments(Protocol):
    """Protocol for booru clients supporting comment operations."""

    @property
    def comments(self) -> CommentsResource:
        """Resource for retrieving post comments."""


@runtime_checkable
class SupportsTags(Protocol):
    """Protocol for booru clients supporting tag operations."""

    @property
    def tags(self) -> TagsResource:
        """Resource for searching and retrieving tags."""


@runtime_checkable
class SupportsPools(Protocol):
    """Protocol for booru clients supporting pool operations."""

    @property
    def pools(self) -> PoolsResource:
        """Resource for browsing and retrieving post pools."""
