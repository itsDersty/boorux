from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.engines.base import BaseBooruEngine
from picture_api.core.enums import Rating
from picture_api.core.models.base import Pool
from picture_api.core.models.moebooru import (
    MoebooruComment,
    MoebooruPoolDetail,
    MoebooruPost,
    MoebooruTag,
)
from picture_api.core.queries.base import (
    CommentQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)
from picture_api.core.queries.moebooru import MoebooruPoolDetailQuery


class MoebooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[MoebooruPost]:
        return await self._get_json(
            "/post.json",
            model=Sequence[MoebooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"), rating=query.get("rating")
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            },
        )

    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[MoebooruComment]:
        return await self._get_json(
            "/comment.json",
            model=Sequence[MoebooruComment],
            params={"post_id": query.get("post_id")},
        )

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[MoebooruTag]:
        return await self._get_json(
            "/tag.json",
            model=Sequence[MoebooruTag],
            params={
                "id": query.get("id"),
                "limit": query.get("limit"),
                # Konachan supports many different parameters for tag search, but universal tag query doesn't. safebooru api is very poor
                # TODO: since we have queries/moebooru.py, i can add these params to MoebooruTagQuery
            },
        )

    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[Pool]:
        return await self._get_json(
            "/pool.json",
            model=Sequence[Pool],
            params={
                "query": query.get("name_contains"),
                "page": query.get("page"),
            },
        )

    async def pool_get(
        self, pool_id: int, **query: Unpack[MoebooruPoolDetailQuery]
    ) -> MoebooruPoolDetail:
        return await self._get_json(
            "/pool/show.json",
            model=MoebooruPoolDetail,
            params={
                "id": pool_id,
                "page": query.get("page"),
            },
        )
