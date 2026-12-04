from typing import NotRequired

from typing_extensions import TypedDict

from boorux.core.enums import Rating


class PostQuery(TypedDict):
    """Base query parameters for fetching posts."""

    tags: NotRequired[list[str]]
    """List of tags to filter by. Defaults to no tag filtering."""

    limit: NotRequired[int]
    """Maximum number of posts to return per page. Defaults depend on the engine."""

    rating: NotRequired[Rating]
    """Content safety rating filter."""

    page: NotRequired[int]
    """Page number to retrieve, 1-indexed. Defaults to 1."""

    md5: NotRequired[str]
    """MD5 checksum hash of the media file to look up."""


class CommentQuery(TypedDict):
    """Base query parameters for fetching comments."""

    post_id: NotRequired[int]
    """Filter comments belonging to a specific post ID."""


class TagQuery(TypedDict):
    """Base query parameters for fetching tags."""

    id: NotRequired[int]
    """Filter by specific tag ID."""

    limit: NotRequired[int]
    """Maximum number of tags to return. Defaults depend on the engine."""


class PoolQuery(TypedDict):
    """Base query parameters for fetching pools."""

    name_contains: NotRequired[str]
    """Filter pools whose name contains this substring."""

    page: NotRequired[int]
    """Page number to retrieve, 1-indexed. Defaults to 1."""
