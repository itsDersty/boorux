from abc import ABC, abstractmethod

from httpx import AsyncClient

from picture_api.core.models import Post, Query


class BaseBooruClient(ABC):
    def __init__(self, base_url: str, httpx_client: AsyncClient) -> None:
        self.base_url = base_url
        self.httpx_client = httpx_client

    """List posts."""

    @abstractmethod
    async def list_posts(self, query: Query) -> list[Post]: ...
