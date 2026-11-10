import xml.etree.ElementTree as ET
from typing import ClassVar

from httpx import AsyncClient

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models import (
    Comment,
    CommentQuery,
    Post,
    PostQuery,
    Tag,
    TagQuery,
)


class SafebooruClient(BaseBooruClient):
    """Safebooru.org client."""

    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    def __init__(self, *, httpx_client: AsyncClient):
        super().__init__(base_url="https://safebooru.org", httpx_client=httpx_client)

    async def post_list(self, query: PostQuery) -> list[Post]:
        tags = query.tags.copy()
        if query.rating:
            tags.append(f"rating:{self.rating_names[query.rating]}")

        params = {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "json": 1,
            "tags": " ".join(tags),
            "limit": query.limit,
            "pid": query.page - 1,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/index.php",
            params=params,
        )
        response.raise_for_status()
        if len(response.text) == 0:
            return []
        body = response.json()

        return [Post.model_validate(item) for item in body]

    async def comment_list(self, query: CommentQuery) -> list[Comment]:
        params = {
            "page": "dapi",
            "s": "comment",
            "q": "index",
            "post_id": query.post_id,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/index.php",
            params=params,
        )
        response.raise_for_status()
        body = ET.fromstring(response.content)

        return [
            Comment.model_validate(comment.attrib)
            for comment in body.findall("comment")
        ]

    async def tag_list(self, query: TagQuery) -> list[Tag]:
        params = {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "id": query.id,
            "limit": query.limit,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/index.php",
            params=params,
        )
        response.raise_for_status()
        body = ET.fromstring(response.content)

        return [Tag.model_validate(tag.attrib) for tag in body.findall("tag")]
