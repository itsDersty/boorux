from typing import NotRequired, TypedDict

from picture_api.core.enums import Rating


class PostQuery(TypedDict):
    tags: NotRequired[list[str]]
    limit: NotRequired[int]
    rating: NotRequired[Rating]
    page: NotRequired[int]


class PostDetailQuery(TypedDict):
    # TODO: i hate that typeddicts with id only field. I want to just use id:int as argument but i think it would cause non consistent code issue
    id: int


class CommentQuery(TypedDict):
    post_id: NotRequired[int]


class CommentDetailQuery(TypedDict):
    # TODO: check PostDetailQuery's TODO
    id: int


class TagQuery(TypedDict):
    id: NotRequired[int]
    limit: NotRequired[int]


class TagDetailQuery(TypedDict):
    # TODO: check PostDetailQuery's TODO
    id: int


class PoolQuery(TypedDict):
    name_contains: NotRequired[str]
    page: NotRequired[int]


class PoolDetailQuery(TypedDict):
    # NOTE: it's okay to use detail query here, because moebooru's one have `page` too
    id: int
