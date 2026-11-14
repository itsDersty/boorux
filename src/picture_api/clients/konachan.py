from typing import ClassVar, Unpack

from httpx import AsyncClient

from picture_api.clients.base import BaseMoebooruClient
from picture_api.core.enums import Rating
from picture_api.core.models import (
    Comment,
    Pool,
    PoolDetail,
    Post,
    Tag,
)
from picture_api.core.queries import (
    CommentQuery,
    PoolDetailQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)


class KonachanClient(BaseMoebooruClient):
    """Konachan client."""

    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    def __init__(self, *, httpx_client: AsyncClient):
        super().__init__(base_url="https://konachan.com", httpx_client=httpx_client)
        # TODO: .com domain is primary now, i guess that will be better? rating:safe could be applied anyway so why not

    async def post_list(self, **query: Unpack[PostQuery]) -> list[Post]:
        tags = query["tags"].copy()  # TODO: make tags not required parameter
        if rating := query.get("rating"):
            tags.append(f"rating:{self.rating_names[rating]}")

        params = {
            "tags": " ".join(tags),
            # TODO: could i somehow move .join thing somewhere? I will use it across every client
            "limit": query.get("limit"),
            "page": query.get("page"),
        }
        response = await self.httpx_client.get(
            f"{self.base_url}/post.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Post.model_validate(post) for post in body]

    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]:
        params = {"post_id": query.get("post_id")}

        response = await self.httpx_client.get(
            f"{self.base_url}/comment.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Comment.model_validate(comment) for comment in body]

    async def tag_list(self, **query: Unpack[TagQuery]) -> list[Tag]:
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

        return [Tag.model_validate(tag) for tag in body]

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
