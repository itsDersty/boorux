from typing import Literal, NotRequired

from boorux.core.queries.base import PostQuery, TagQuery

type GelbooruPostOrder = Literal[
    "id",
    "id_asc",
    "id_desc",
    "score",
    "score_asc",
    "score_desc",
    "height",
    "height_asc",
    "height_desc",
    "width",
    "width_asc",
    "width_desc",
    "updated",
    "updated_asc",
    "updated_desc",
]


class GelbooruPostQuery(PostQuery):
    """Query parameters for fetching posts from Gelbooru-based engines."""

    order: NotRequired[GelbooruPostOrder]
    """Sort order for posts (e.g., `'score_desc'`, `'id_desc'`, `'updated_desc'`)."""


class GelbooruTagQuery(TagQuery):
    """Query parameters for fetching tags from Gelbooru-based engines."""

    name: NotRequired[str]
    """Exact tag name match."""

    name_matches: NotRequired[str]
    """Pattern or substring to match tag names. Works with or without `*` wildcards."""
    # NOTE: gelbooru accepts only '%' wildcards. All '*' should be converted to '%' before API call
    # Check src/boorux/engines/gelbooru.py:41 for details.
    # maybe in the future i will add wildcard_symbol class string to BaseBooruClient
