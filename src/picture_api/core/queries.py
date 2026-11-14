from typing import NotRequired, TypedDict

from picture_api.core.enums import Rating


class PostQuery(TypedDict):
    tags: NotRequired[list[str]]
    limit: NotRequired[int]
    rating: NotRequired[Rating]
    page: NotRequired[int]


class CommentQuery(TypedDict):
    post_id: NotRequired[int]


class TagQuery(TypedDict):
    id: NotRequired[int]
    limit: NotRequired[int]


class PoolQuery(TypedDict):
    query: NotRequired[str]
    page: NotRequired[int]


class PoolDetailQuery(TypedDict):
    id: int
    page: NotRequired[int]
