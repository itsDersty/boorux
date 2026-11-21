from typing import Literal, NotRequired, TypedDict

from boorux.core.queries.base import PostQuery, TagQuery

type MoebooruPostOrder = Literal[
    "id",
    "id_desc",
    "score",
    "score_asc",
    "mpixels",
    "mpixels_asc",
    "landscape",
    "portrait",
    "vote",
    "random",
]


class MoebooruPostQuery(PostQuery):
    """Query parameters for fetching posts from Moebooru-based engines."""

    order: NotRequired[MoebooruPostOrder]
    """Sort order for posts (e.g., `'score'`, `'random'`, `'id_desc'`)."""


class MoebooruTagQuery(TagQuery):
    """Query parameters for fetching tags from Moebooru-based engines."""

    page: NotRequired[int]
    """Page number to retrieve, 1-indexed. Defaults to 1."""

    order: NotRequired[Literal["date", "count", "name"]]
    """Sort order for tags (`'date'`, `'count'`, or `'name'`)."""

    after_id: NotRequired[int]
    """Retrieve tags with an ID greater than this value for pagination."""

    name_matches: NotRequired[str]
    """Pattern or substring to match tag names. Works with or without `*` wildcards."""


class MoebooruPoolDetailQuery(TypedDict):
    """Query parameters for fetching pool details from Moebooru-based engines."""

    page: NotRequired[int]
    """Page number of posts within the pool to retrieve, 1-indexed. Defaults to 1."""
