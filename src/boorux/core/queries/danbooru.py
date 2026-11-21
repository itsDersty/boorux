from datetime import date
from typing import Literal, NotRequired

from boorux.core.enums import TagCategory
from boorux.core.queries.base import (
    CommentQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)

type DanbooruDate = date | str

type DanbooruPostOrder = Literal[
    "id",
    "id_asc",
    "id_desc",
    "created_at",
    "created_at_asc",
    "change",
    "change_asc",
    "score",
    "score_asc",
    "favcount",
    "favcount_asc",
    "upvotes",
    "downvotes",
    "rank",
    "mpixels",
    "mpixels_asc",
    "filesize",
    "filesize_asc",
    "landscape",
    "portrait",
    "comment",
    "comment_asc",
    "comment_bumped",
    "comment_bumped_asc",
    "note",
    "note_asc",
    "artcomm",
    "artcomm_asc",
    "tagcount",
    "tagcount_asc",
    "comments",
    "comments_asc",
    "notes",
    "notes_asc",
    "pools",
    "pools_asc",
    "random",
    "md5",
    "md5_asc",
    "none",
    "custom",
]


class DanbooruPostQuery(PostQuery):
    """Query parameters for fetching posts from Danbooru."""

    order: NotRequired[DanbooruPostOrder]
    """Sort order for posts (e.g., `'score'`, `'random'`, `'id_desc'`)."""

    before_id: NotRequired[int]
    """Fetch posts before this ID (cursor pagination; sets page to `b{before_id}`)."""

    after_id: NotRequired[int]
    """Fetch posts after this ID (cursor pagination; sets page to `a{after_id}`)."""


class DanbooruCommentQuery(CommentQuery):
    """Query parameters for fetching comments from Danbooru."""

    id: NotRequired[int]
    """Filter by specific comment ID."""

    limit: NotRequired[int]
    """Maximum number of comments to return per page (server default is 20)."""

    page: NotRequired[int]
    """Page number to retrieve, 1-indexed. Defaults to 1."""

    score: NotRequired[int]
    """Filter comments by exact score."""

    created_at: NotRequired[DanbooruDate]
    """Filter by creation date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    updated_at: NotRequired[DanbooruDate]
    """Filter by update date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    body: NotRequired[str]
    """Filter comments containing specific text in their body."""

    creator_id: NotRequired[int]
    """Filter comments by the author's user ID."""

    creator_name: NotRequired[str]
    """Filter comments by the author's username."""

    is_deleted: NotRequired[bool]
    """Filter by whether the comment is deleted."""

    is_sticky: NotRequired[bool]
    """Filter by whether the comment is pinned."""

    is_edited: NotRequired[bool]
    """Filter by whether the comment has been edited."""

    do_not_bump_post: NotRequired[bool]
    """Filter by whether the comment suppressed bumping the post."""

    order: NotRequired[
        Literal[
            "id_asc",
            "created_at",
            "created_at_desc",
            "created_at_asc",
            "post_id",
            "post_id_desc",
            "score",
            "score_desc",
            "score_asc",
            "updated_at",
            "updated_at_desc",
            "updated_at_asc",
            "custom",
        ]
    ]
    """Sort order for comments."""


class DanbooruTagQuery(TagQuery):
    """Query parameters for fetching tags from Danbooru."""

    page: NotRequired[int]
    """Page number to retrieve, 1-indexed. Defaults to 1."""

    category: NotRequired[TagCategory]
    """Filter tags by category (`TagCategory.ARTIST`, `TagCategory.CHARACTER`, etc.)."""

    post_count: NotRequired[int]
    """Filter tags matching a specific post count."""

    created_at: NotRequired[DanbooruDate]
    """Filter by creation date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    updated_at: NotRequired[DanbooruDate]
    """Filter by update date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    name: NotRequired[str]
    """Exact tag name match."""

    name_matches: NotRequired[str]
    """Wildcard tag pattern match. Requires an asterisk (e.g., `'*hat*'` or `'cat*'`)."""

    name_or_alias_matches: NotRequired[str]
    """Wildcard match against the tag name or any of its aliases."""

    fuzzy_name_matches: NotRequired[str]
    """Approximate or typo-tolerant tag name match."""

    hide_empty: NotRequired[bool]
    """Whether to exclude tags with zero post count."""

    is_deprecated: NotRequired[bool]
    """Filter by whether the tag is marked as deprecated."""

    order: NotRequired[Literal["name", "date", "count", "similarity", "custom"]]
    """Sort order for tags (`'count'`, `'name'`, `'date'`, `'similarity'`, `'custom'`)."""


class DanbooruPoolQuery(PoolQuery):
    """Query parameters for fetching pools from Danbooru."""

    id: NotRequired[int]
    """Filter by specific pool ID."""

    limit: NotRequired[int]
    """Maximum number of pools to return per page (server default is 20)."""

    created_at: NotRequired[DanbooruDate]
    """Filter by creation date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    updated_at: NotRequired[DanbooruDate]
    """Filter by update date (`YYYY-MM-DD` or range syntax like `>2026-01-01`)."""

    name: NotRequired[str]
    """Exact pool name match."""

    description: NotRequired[str]
    """Filter pools containing this text in their description."""

    post_tags_match: NotRequired[str]
    """Filter pools containing posts matching given tag criteria."""

    category: NotRequired[Literal["series", "collection"]]
    """Filter pools by category (`'series'` or `'collection'`)."""

    is_deleted: NotRequired[bool]
    """Filter by whether the pool has been marked as deleted."""

    order: NotRequired[Literal["name", "created_at", "post_count", "custom"]]
    """Sort order for pools (`'name'`, `'created_at'`, `'post_count'`, `'custom'`)."""
