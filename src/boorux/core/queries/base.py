from typing import NotRequired, TypedDict

from boorux.core.enums import Rating


class PostQuery(TypedDict):
    tags: NotRequired[list[str]]
    limit: NotRequired[int]
    rating: NotRequired[Rating]
    page: NotRequired[int]
    md5: NotRequired[str]


class CommentQuery(TypedDict):
    post_id: NotRequired[int]


class TagQuery(TypedDict):
    id: NotRequired[int]
    limit: NotRequired[int]


class PoolQuery(TypedDict):
    name_contains: NotRequired[str]
    page: NotRequired[int]
