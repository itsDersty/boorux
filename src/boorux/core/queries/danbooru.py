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
    # TODO: maybe i can add free tags here? e.g. score, age, etc. like i made the rating and order thing
    order: NotRequired[DanbooruPostOrder]
    before_id: NotRequired[int]
    after_id: NotRequired[int]


class DanbooruCommentQuery(CommentQuery):
    id: NotRequired[int]
    limit: NotRequired[int]
    page: NotRequired[int]

    score: NotRequired[int]
    created_at: NotRequired[DanbooruDate]
    updated_at: NotRequired[DanbooruDate]
    body: NotRequired[str]

    creator_id: NotRequired[int]
    creator_name: NotRequired[str]

    is_deleted: NotRequired[bool]
    is_sticky: NotRequired[bool]
    is_edited: NotRequired[bool]
    do_not_bump_post: NotRequired[bool]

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


class DanbooruTagQuery(TagQuery):
    page: NotRequired[int]

    category: NotRequired[TagCategory]
    post_count: NotRequired[int]
    created_at: NotRequired[DanbooruDate]
    updated_at: NotRequired[DanbooruDate]

    name: NotRequired[str]
    name_matches: NotRequired[str]
    name_or_alias_matches: NotRequired[str]
    fuzzy_name_matches: NotRequired[str]

    hide_empty: NotRequired[bool]
    is_deprecated: NotRequired[bool]

    order: NotRequired[Literal["name", "date", "count", "similarity", "custom"]]


class DanbooruPoolQuery(PoolQuery):
    id: NotRequired[int]
    limit: NotRequired[int]

    created_at: NotRequired[DanbooruDate]
    updated_at: NotRequired[DanbooruDate]

    name: NotRequired[str]
    description: NotRequired[str]
    post_tags_match: NotRequired[str]
    category: NotRequired[Literal["series", "collection"]]

    is_deleted: NotRequired[bool]

    order: NotRequired[Literal["name", "created_at", "post_count", "custom"]]
