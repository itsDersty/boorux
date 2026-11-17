from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models.base import Comment, Pool, PoolDetail
from picture_api.core.models.moebooru import MoebooruPost, MoebooruTag
from picture_api.core.queries.base import (
    CommentQuery,
    PoolDetailQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)


class BaseMoebooruClient(BaseBooruClient):
    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[MoebooruPost]:
        params = {
            "tags": self._build_tags(
                tags=query.get("tags"), rating=query.get("rating")
            ),
            "limit": query.get("limit"),
            "page": query.get("page"),
        }
        response = await self.httpx_client.get(
            f"{self.base_url}/post.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [MoebooruPost.model_validate(post) for post in body]

    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]:
        params = {"post_id": query.get("post_id")}

        response = await self.httpx_client.get(
            f"{self.base_url}/comment.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Comment.model_validate(comment) for comment in body]

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[MoebooruTag]:
        params = {
            "id": query.get("id"),
            "limit": query.get("limit"),
            # Konachan supports many different parameters for tag search, but universal tag query doesn't. safebooru api is very poor
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/tag.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [MoebooruTag.model_validate(tag) for tag in body]

    async def pool_list(self, **query: Unpack[PoolQuery]) -> list[Pool]:
        params = {
            "query": query.get("query"),
            "page": query.get("page"),
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pool.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Pool.model_validate(pool) for pool in body]

    async def pool_get(self, **query: Unpack[PoolDetailQuery]) -> PoolDetail:
        params = {
            "id": query["id"],
            "page": query.get("page"),
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pool/show.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return PoolDetail.model_validate(body)
