from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.engines.base import BaseBooruEngine
from picture_api.core.enums import Rating
from picture_api.core.models.gelbooru import GelbooruComment, GelbooruPost, GelbooruTag
from picture_api.core.queries.base import (
    CommentQuery,
    PostQuery,
    TagQuery,
)

# TODO: gelbooru.com supports users api, but safebooru doesn't. Maybe i will divide them somehow?
# TODO: gelbooru.com requires authroization, but i still didn't implement it.


class GelbooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[GelbooruPost]:
        return await self._get_json(
            "/index.php",
            model=Sequence[GelbooruPost],
            params={
                "page": "dapi",
                "s": "post",
                "q": "index",
                "json": 1,
                "tags": self._build_tags(
                    tags=query.get("tags"), rating=query.get("rating")
                ),
                "limit": query.get("limit"),
                "pid": query.get("page", 1) - 1,
            },
        )

    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[GelbooruComment]:
        return await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruComment],
            params={
                "page": "dapi",
                "s": "comment",
                "q": "index",
                "post_id": query.get("post_id"),
            },
        )

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[GelbooruTag]:
        return await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "id": query.get("id"),
                "limit": query.get("limit"),
            },
        )
