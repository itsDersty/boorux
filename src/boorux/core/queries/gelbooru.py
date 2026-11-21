from typing import Literal, NotRequired

from boorux.core.queries.base import PostQuery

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
