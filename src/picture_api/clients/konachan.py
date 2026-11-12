from typing import ClassVar

from httpx import AsyncClient

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models import (
    Comment,
    CommentQuery,
    Pool,
    PoolDetail,
    PoolDetailQuery,
    PoolQuery,
    Post,
    PostQuery,
    Tag,
    TagQuery,
)


class KonachanClient(BaseBooruClient):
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

    async def post_list(self, query: PostQuery) -> list[Post]:
        tags = query.tags.copy()
        if query.rating:
            tags.append(f"rating:{self.rating_names[query.rating]}")

        params = {
            "tags": " ".join(tags),
            # TODO: could i somehow move .join thing somewhere? I will use it across every client
            "limit": query.limit,
            "page": query.page,
        }
        response = await self.httpx_client.get(
            f"{self.base_url}/post.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Post.model_validate(post) for post in body]

    async def comment_list(self, query: CommentQuery) -> list[Comment]:
        params = {"post_id": query.post_id}

        response = await self.httpx_client.get(
            f"{self.base_url}/comment.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Comment.model_validate(comment) for comment in body]

    async def tag_list(self, query: TagQuery) -> list[Tag]:
        params = {
            "id": query.id,
            "limit": query.limit,
            # Konachan supports many different parameters for tag search, but universal tag query doesn't. safebooru api is very poor
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/tag.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Tag.model_validate(tag) for tag in body]

    async def pool_list(self, query: PoolQuery) -> list[Pool]:
        params = {
            "query": query.query,
            "page": query.page,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pool.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Pool.model_validate(pool) for pool in body]

    async def pool_get(self, query: PoolDetailQuery) -> PoolDetail:
        params = {
            "id": query.id,
            "page": query.page,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pool/show.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return PoolDetail.model_validate(body)
