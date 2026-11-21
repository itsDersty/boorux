from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.clients.engines.base import BaseBooruEngine
from boorux.core.enums import Rating
from boorux.core.models.danbooru import (
    DanbooruComment,
    DanbooruPool,
    DanbooruPost,
    DanbooruTag,
)
from boorux.core.queries.danbooru import (
    DanbooruCommentQuery,
    DanbooruPoolQuery,
    DanbooruPostQuery,
    DanbooruTagQuery,
)


class DanbooruEngine(BaseBooruEngine):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "sensitive",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(
        self, **query: Unpack[DanbooruPostQuery]
    ) -> Sequence[DanbooruPost]:
        page: int | str | None = query.get("page")
        if (before_id := query.get("before_id")) is not None:
            page = f"b{before_id}"
        elif (after_id := query.get("after_id")) is not None:
            page = f"a{after_id}"

        return await self._get_json(
            "/posts.json",
            model=Sequence[DanbooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={"md5": query.get("md5")},
                ),
                "limit": query.get("limit"),
                "page": page,
                "random": query.get("random"),
            },
        )

    async def post_get(self, post_id: int) -> DanbooruPost:
        # TODO: maybe we can accept post id OR md5 hash here? What about another engines?
        return await self._get_json(f"/posts/{post_id}.json", model=DanbooruPost)

    async def comment_list(
        self, **query: Unpack[DanbooruCommentQuery]
    ) -> Sequence[DanbooruComment]:
        return await self._get_json(
            "/comments.json",
            model=Sequence[DanbooruComment],
            params={
                "group_by": "comment",
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[post_id]": query.get("post_id"),
                "search[score]": query.get("score"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[body]": query.get("body"),
                "search[creator_id]": query.get("creator_id"),
                "search[creator_name]": query.get("creator_name"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[is_sticky]": query.get("is_sticky"),
                "search[is_edited]": query.get("is_edited"),
                "search[do_not_bump_post]": query.get("do_not_bump_post"),
                "search[order]": query.get("order"),
            },
        )

    async def comment_get(self, comment_id: int) -> DanbooruComment:
        return await self._get_json(
            f"/comments/{comment_id}.json", model=DanbooruComment
        )

    async def tag_list(
        self, **query: Unpack[DanbooruTagQuery]
    ) -> Sequence[DanbooruTag]:
        return await self._get_json(
            "/tags.json",
            model=Sequence[DanbooruTag],
            params={
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[category]": query.get("category"),
                "search[post_count]": query.get("post_count"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[name_matches]": query.get("name_matches"),
                "search[name_or_alias_matches]": query.get("name_or_alias_matches"),
                "search[fuzzy_name_matches]": query.get("fuzzy_name_matches"),
                "search[hide_empty]": query.get("hide_empty"),
                "search[is_deprecated]": query.get("is_deprecated"),
                "search[order]": query.get("order"),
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
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[name_contains]": query.get("name_contains"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[description]": query.get("description"),
                "search[post_tags_match]": query.get("post_tags_match"),
                "search[category]": query.get("category"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[order]": query.get("order"),
            },
        )

    async def pool_get(self, pool_id: int) -> DanbooruPool:
        return await self._get_json(f"/pools/{pool_id}.json", model=DanbooruPool)
