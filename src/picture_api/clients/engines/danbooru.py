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
        data = await self._get_json(
            "/posts.json",
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"), rating=query.get("rating")
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            },
        )

        # TODO: validation inside generators is slower than TypeAdapter() thing
        return [DanbooruPost.model_validate(post) for post in data]

    async def post_get(self, post_id: int) -> DanbooruPost:
        data = await self._get_json(f"/posts/{post_id}.json")
        return DanbooruPost.model_validate(data)

    async def comment_list(
        self, **query: Unpack[DanbooruCommentQuery]
    ) -> Sequence[DanbooruComment]:
        data = await self._get_json(
            "/comments.json",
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

        return [DanbooruComment.model_validate(comment) for comment in data]

    async def comment_get(self, comment_id: int) -> Comment:
        data = await self._get_json(f"/comments/{comment_id}.json")
        return Comment.model_validate(data)

    async def tag_list(
        self, **query: Unpack[DanbooruTagQuery]
    ) -> Sequence[DanbooruTag]:

        data = await self._get_json(
            "/tags.json",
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

        return [DanbooruTag.model_validate(tag) for tag in data]

    async def tag_get(self, tag_id: int) -> DanbooruTag:
        data = await self._get_json(f"/tags/{tag_id}.json")
        return DanbooruTag.model_validate(data)

    async def pool_list(
        self, **query: Unpack[DanbooruPoolQuery]
    ) -> Sequence[DanbooruPool]:
        data = await self._get_json(
            "/pools.json",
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

        return [DanbooruPool.model_validate(pool) for pool in data]

    async def pool_get(self, pool_id: int) -> DanbooruPool:
        data = await self._get_json(f"/pools/{pool_id}.json")
        return DanbooruPool.model_validate(data)
