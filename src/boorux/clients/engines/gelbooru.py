from collections.abc import Sequence
from typing import ClassVar, Literal, Unpack

from boorux.clients.engines.base import BaseBooruEngine
from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.gelbooru import GelbooruComment, GelbooruPost, GelbooruTag
from boorux.core.queries.base import (
    CommentQuery,
    TagQuery,
)
from boorux.core.queries.gelbooru import GelbooruPostOrder, GelbooruPostQuery


class GelbooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    @staticmethod
    def _process_order(order: Literal[GelbooruPostOrder] | None) -> str | None:
        if not order:
            return None
        return order.replace(":", "_")

    async def post_list(
        self, **query: Unpack[GelbooruPostQuery]
    ) -> Sequence[GelbooruPost]:
        return await self._get_json(
            "/index.php",
            model=Sequence[GelbooruPost],
            params={
                "page": "dapi",
                "s": "post",
                "q": "index",
                "json": 1,
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={
                        "md5": query.get("md5"),
                        "sort": self._process_order(query.get("order")),
                    },
                ),
                "limit": query.get("limit"),
                "pid": max(0, query.get("page", 1) - 1),
            },
        )

    async def post_get(self, post_id: int) -> GelbooruPost:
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
            raise NotFoundError(f"Post id{post_id} wasn't found!")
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

    async def tag_get(self, tag_id: int) -> GelbooruTag:
        tags = await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "id": tag_id,
            },
        )
        if not tags:
            raise NotFoundError(f"Tag id{tag_id} wasn't found!")
        return tags[0]
