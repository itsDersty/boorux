from typing import Literal, NotRequired, TypedDict

from boorux.core.queries.base import TagQuery


class MoebooruTagQuery(TagQuery):
    page: NotRequired[int]
    order: NotRequired[Literal["date", "count", "name"]]
    after_id: NotRequired[int]
    name_matches: NotRequired[str]


class MoebooruPoolDetailQuery(TypedDict):
    page: NotRequired[int]
