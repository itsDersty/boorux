from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.clients.engines.base import BaseBooruEngine
from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.gelbooru import GelbooruComment, GelbooruPost, GelbooruTag
from boorux.core.queries.base import (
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

    async def post_get(self, post_id: int) -> GelbooruPost:  # TODO: test this
        posts = await self._get_json(
            "/index.php",
            model=Sequence[GelbooruPost],
            params={
                "page": "dapi",
                "s": "post",
                "q": "index",
                "json": 1,
                "id": post_id,
            },
        )
        if not posts:
            raise NotFoundError
        return posts[0]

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

    # NOTE: gelbooru engine doesn't support comment_get!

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

    async def tag_get(self, tag_id: int) -> GelbooruTag:  # TODO: test this
        tags = await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "json": 1,
                "id": tag_id,
            },
        )
        if not tags:
            raise NotFoundError
        return tags[0]
