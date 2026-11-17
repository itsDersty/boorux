import xml.etree.ElementTree as ET
from collections.abc import Sequence
from typing import ClassVar, Unpack

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models.base import (
    Comment,
)
from picture_api.core.models.gelbooru import GelbooruPost, GelbooruTag
from picture_api.core.queries.base import (
    CommentQuery,
    PostQuery,
    TagQuery,
)

# TODO: gelbooru.com supports users api, but safebooru doesn't. Maybe i will divide them somehow?
# TODO: gelbooru.com requires authroization, but i still didn't implement it.


class BaseGelbooruClient(BaseBooruClient):
    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(self, **query: Unpack[PostQuery]) -> Sequence[GelbooruPost]:
        params = {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "json": 1,
            "tags": self._build_tags(
                tags=query.get("tags"), rating=query.get("rating")
            ),
            "limit": query.get("limit"),
            "pid": query.get("page", 1) - 1,
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/index.php",
            params=params,
        )
        response.raise_for_status()
        if not response.content:
            return []
        body = response.json()

        return [GelbooruPost.model_validate(item) for item in body]

    async def comment_list(self, **query: Unpack[CommentQuery]) -> Sequence[Comment]:
        params = {
            "page": "dapi",
            "s": "comment",
            "q": "index",
            "post_id": query.get("post_id"),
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

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[GelbooruTag]:
        params = {
            "page": "dapi",
            "s": "tag",
            "q": "index",
            "id": query.get("id"),
            "limit": query.get("limit"),
        }

        response = await self.httpx_client.get(
            f"{self.base_url}/index.php",
            params=params,
        )
        response.raise_for_status()
        body = ET.fromstring(response.content)

        return [GelbooruTag.model_validate(tag.attrib) for tag in body.findall("tag")]
