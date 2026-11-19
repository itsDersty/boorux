from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.engines.base import BaseBooruEngine
from picture_api.core.enums import Rating
from picture_api.core.models.base import Comment
from picture_api.core.models.danbooru import (
    DanbooruComment,
    DanbooruPool,
    DanbooruPost,
    DanbooruTag,
)
from picture_api.core.queries.base import (
    PostQuery,
)
from picture_api.core.queries.danbooru import (
    DanbooruCommentQuery,
    DanbooruPoolQuery,
    DanbooruTagQuery,
)


class DanbooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "sensitive",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[DanbooruPost]:
        return await self._get_json(
            "/posts.json",
            model=Sequence[DanbooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"), rating=query.get("rating")
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            },
        )

    async def post_get(self, post_id: int) -> DanbooruPost:
        return await self._get_json(f"/posts/{post_id}.json", model=DanbooruPost)

    async def comment_list(
        self, **query: Unpack[DanbooruCommentQuery]
    ) -> Sequence[DanbooruComment]:
        return await self._get_json(
            "/comments.json",
            model=Sequence[DanbooruComment],
            params={
                "search[post_id]": query.get("post_id"),
                "search[score]": query.get("score"),
                "search[created_at]": query.get("created_at"),
                "search[body]": query.get("body"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[is_sticky]": query.get("is_sticky"),
                "search[is_edited]": query.get("is_edited"),
                "search[do_not_bump_post]": query.get("do_not_bump_post"),
            },
        )

    async def comment_get(self, comment_id: int) -> Comment:
        return await self._get_json(f"/comments/{comment_id}.json", model=Comment)

    async def tag_list(
        self, **query: Unpack[DanbooruTagQuery]
    ) -> Sequence[DanbooruTag]:
        return await self._get_json(
            "/tags.json",
            model=Sequence[DanbooruTag],
            params={
                "search[id]": query.get("id"),
                "limit": query.get("limit"),
                "search[category]": query.get("category"),
                "search[post_count]": query.get("post_count"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[is_deprecated]": query.get("is_deprecated"),
            },
        )

    async def tag_get(self, tag_id: int) -> DanbooruTag:
        return await self._get_json(f"/tags/{tag_id}.json", model=DanbooruTag)

    async def pool_list(
        self, **query: Unpack[DanbooruPoolQuery]
    ) -> Sequence[DanbooruPool]:
        return await self._get_json(
            "/pools.json",
            model=Sequence[DanbooruPool],
            params={
                "search[name_contains]": query.get("name_contains"),
                "page": query.get("page"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[description]": query.get("description"),
                "search[is_deleted]": query.get("is_deleted"),
            },
        )

    async def pool_get(self, pool_id: int) -> DanbooruPool:
        return await self._get_json(f"/pools/{pool_id}.json", model=DanbooruPool)
