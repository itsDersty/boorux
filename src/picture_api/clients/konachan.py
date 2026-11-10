from typing import ClassVar
from xml.etree import ElementTree as ET

from httpx import AsyncClient

from picture_api.clients.base import BaseBooruClient
from picture_api.core.enums import Rating
from picture_api.core.models import Post, PostQuery


class KonachanClient(BaseBooruClient):
    """Konachan.net client."""

    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    def __init__(self, httpx_client: AsyncClient):
        super().__init__(base_url="https://konachan.net", httpx_client=httpx_client)
        # fuck nsfw domain. TODO: but anyway i should add it as optional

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
            f"{self.base_url}/post.xml",
            params=params,
        )
        response.raise_for_status()
        body = ET.fromstring(response.content)

        return [Post.model_validate(post.attrib) for post in body.findall("post")]

    async def comment_list(self, query):
        raise NotImplementedError

    async def tag_list(self, query):
        raise NotImplementedError
