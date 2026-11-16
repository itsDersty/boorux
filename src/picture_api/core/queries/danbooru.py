from typing import NotRequired

from picture_api.core.enums import TagCategory
from picture_api.core.queries.base import CommentQuery, PoolQuery, TagQuery

# TODO: add DanbooruPostQuery


class DanbooruCommentQuery(CommentQuery):
    score: NotRequired[int]
    created_at: NotRequired[int]
    updated_at: NotRequired[int]

    body: NotRequired[str]

    is_deleted: NotRequired[bool]
    is_sticky: NotRequired[bool]
    is_edited: NotRequired[bool]
    do_not_bump_post: NotRequired[bool]
    # TODO: add orders


class DanbooruTagQuery(TagQuery):
    category: NotRequired[TagCategory]
    post_count: NotRequired[int]
    created_at: NotRequired[int]
    updated_at: NotRequired[int]

    name: NotRequired[str]

    is_deprecated: NotRequired[bool]
    # TODO: theres more parameters but i will implement them later


class DanbooruPoolQuery(PoolQuery):
    created_at: NotRequired[int]
    updated_at: NotRequired[int]

    name: NotRequired[str]
    description: NotRequired[str]

    # TODO: post_ids

    is_deleted: NotRequired[bool]

    # TODO: dtext_links, and Special search parameters


# TODO: DanbooruPoolDetailQuery - same as PoolDetailQuery
