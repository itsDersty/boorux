from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.base import BaseBooruClient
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


class BaseDanbooruClient(BaseBooruClient):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "sensitive",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[DanbooruPost]:
        params = self._clean_params(
            {
                "tags": self._build_tags(
                    tags=query.get("tags"), rating=query.get("rating")
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            }
        )
        response = await self.httpx_client.get(
            f"{self.base_url}/posts.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [DanbooruPost.model_validate(post) for post in body]

    async def post_get(self, post_id: int) -> DanbooruPost:
        response = await self.httpx_client.get(f"{self.base_url}/posts/{post_id}.json")
        response.raise_for_status()
        body = response.json()
        return DanbooruPost.model_validate(body)

    async def comment_list(
        self, **query: Unpack[DanbooruCommentQuery]
    ) -> Sequence[DanbooruComment]:  # ty: ignore[incompatible-method-override]
        params = self._clean_params(
            {
                "search[post_id]": query.get("post_id"),
                "search[score]": query.get("score"),
                "search[created_at]": query.get("created_at"),
                "search[body]": query.get("body"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[is_sticky]": query.get("is_sticky"),
                "search[is_edited]": query.get("is_edited"),
                "search[do_not_bump_post]": query.get("do_not_bump_post"),
            }
        )

        response = await self.httpx_client.get(
            f"{self.base_url}/comments.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [DanbooruComment.model_validate(comment) for comment in body]

    async def comment_get(self, comment_id: int) -> Comment:
        response = await self.httpx_client.get(
            f"{self.base_url}/comments/{comment_id}.json"
        )
        response.raise_for_status()
        body = response.json()
        return Comment.model_validate(body)

    async def tag_list(
        self, **query: Unpack[DanbooruTagQuery]
    ) -> Sequence[DanbooruTag]:  # ty: ignore[incompatible-method-override]

        params = self._clean_params(
            {
                "search[id]": query.get("id"),
                "limit": query.get("limit"),
                "search[category]": query.get("category"),
                "search[post_count]": query.get("post_count"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[is_deprecated]": query.get("is_deprecated"),
            }
        )
        url = f"{self.base_url}/tags.json"

        response = await self.httpx_client.get(url, params=params)
        response.raise_for_status()
        body = response.json()

        return [DanbooruTag.model_validate(tag) for tag in body]

    async def tag_get(self, tag_id: int) -> DanbooruTag:
        response = await self.httpx_client.get(f"{self.base_url}/tags/{tag_id}.json")
        response.raise_for_status()
        body = response.json()
        return DanbooruTag.model_validate(body)

    async def pool_list(
        self, **query: Unpack[DanbooruPoolQuery]
    ) -> Sequence[DanbooruPool]:
        params = self._clean_params(
            {  # TODO: make it better
                "search[name_contains]": query.get("name_contains"),
                "page": query.get("page"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[description]": query.get("description"),
                "search[is_deleted]": query.get("is_deleted"),
            }
        )

        response = await self.httpx_client.get(
            f"{self.base_url}/pools.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [DanbooruPool.model_validate(pool) for pool in body]

    async def pool_get(self, pool_id: int) -> DanbooruPool:
        response = await self.httpx_client.get(f"{self.base_url}/pools/{pool_id}.json")
        response.raise_for_status()
        body = response.json()

        return DanbooruPool.model_validate(body)
