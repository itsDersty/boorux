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
    order: NotRequired[MoebooruPostOrder]


class MoebooruTagQuery(TagQuery):
    page: NotRequired[int]
    order: NotRequired[Literal["date", "count", "name"]]
    after_id: NotRequired[int]
    name_matches: NotRequired[str]


class MoebooruPoolDetailQuery(TypedDict):
    page: NotRequired[int]
