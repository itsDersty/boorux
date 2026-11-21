from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.clients.engines.base import BaseBooruEngine
from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.moebooru import (
    MoebooruComment,
    MoebooruPool,
    MoebooruPoolDetail,
    MoebooruPost,
    MoebooruTag,
)
from boorux.core.queries.base import (
    CommentQuery,
    PoolQuery,
)
from boorux.core.queries.moebooru import (
    MoebooruPoolDetailQuery,
    MoebooruPostQuery,
    MoebooruTagQuery,
)


class MoebooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(
        self, **query: Unpack[MoebooruPostQuery]
    ) -> Sequence[MoebooruPost]:
        return await self._get_json(
            "/post.json",
            model=Sequence[MoebooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={"md5": query.get("md5"), "order": query.get("order")},
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            },
        )

    async def post_get(self, post_id: int) -> MoebooruPost:
        posts = await self._get_json(
            "/post.json", params={"tags": f"id:{post_id}"}, model=Sequence[MoebooruPost]
        )
        if not posts:
            raise NotFoundError(f"Post id{post_id} wasn't found!")
        return posts[0]

    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[MoebooruComment]:
        return await self._get_json(
            "/comment.json",
            model=Sequence[MoebooruComment],
            params={"post_id": query.get("post_id")},
        )

    async def comment_get(self, comment_id: int) -> MoebooruComment:
        return await self._get_json(
            f"/comment/show.json?id={comment_id}",
            model=MoebooruComment,
        )

    async def tag_list(
        self, **query: Unpack[MoebooruTagQuery]
    ) -> Sequence[MoebooruTag]:
        return await self._get_json(
            "/tag.json",
            model=Sequence[MoebooruTag],
            params={
                "id": query.get("id"),
                "limit": query.get("limit"),
                "page": query.get("page"),
                "order": query.get("order"),
                "after_id": query.get("after_id"),
                "name": query.get("name_matches"),
            },
        )

    async def tag_get(self, tag_id: int) -> MoebooruTag:
        tags = await self._get_json(
            "/tag.json", params={"id": tag_id}, model=Sequence[MoebooruTag]
        )
        if not tags:
            raise NotFoundError(f"Tag id{tag_id} wasn't found!")
        return tags[0]

    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[MoebooruPool]:
        return await self._get_json(
            "/pool.json",
            model=Sequence[MoebooruPool],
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
