from typing import ClassVar, Unpack

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models.base import Comment, Pool, PoolDetail, Tag
from picture_api.core.models.danbooru import DanbooruPost
from picture_api.core.queries import (
    CommentQuery,
    PoolDetailQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)


# TODO: this client wasn't tested because of cloudflare captcha, so maybe there's many mistakes
# TODO: danbooru.donmai.us have a way more richer API than others, that's the problem. Post and PostQuery classes have less parameters than API could accept. I need to make DanbooruPost and DanbooruPostQuery classes i guess? Also for another engines.
class BaseDanbooruClient(BaseBooruClient):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "sensitive",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> list[DanbooruPost]:
        params = {
            "tags": self._build_tags(
                tags=query.get("tags"), rating=query.get("rating")
            ),
            "limit": query.get("limit"),
            "page": query.get("page"),
        }
        response = await self.httpx_client.get(
            f"{self.base_url}/posts.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [DanbooruPost.model_validate(post) for post in body]

    # TODO: add post_get()

    async def comment_list(self, **query: Unpack[CommentQuery]) -> list[Comment]:
        params = {"search[post_id]": query.get("post_id")}

        response = await self.httpx_client.get(
            f"{self.base_url}/comments.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Comment.model_validate(comment) for comment in body]

    async def tag_list(self, **query: Unpack[TagQuery]) -> list[Tag]:
        if tag_id := query.get("id"):
            params = {
                "search[id]": tag_id,
                "limit": query.get("limit"),
            }
            url = f"{self.base_url}/tags.json"
        else:
            params = {
                "format": "json",
                "limit": query.get("limit"),
            }
            url = f"{self.base_url}/tags"

        response = await self.httpx_client.get(
            url,
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Tag.model_validate(tag) for tag in body]

    async def pool_list(self, **query: Unpack[PoolQuery]) -> list[Pool]:
        params = {
            "search[name_contains]": query.get("query"),
            "page": query.get("page"),
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pools.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return [Pool.model_validate(pool) for pool in body]

    async def pool_get(self, **query: Unpack[PoolDetailQuery]) -> PoolDetail:
        params = {
            "page": query.get("page"),
            # TODO: I guess page parameter is useless for danbooru. I need to make it only for some clients, not all.
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/pools/{query['id']}.json",
            params=params,
        )
        response.raise_for_status()
        body = response.json()

        return PoolDetail.model_validate(body)
