from abc import ABC, abstractmethod

from httpx import AsyncClient

from picture_api.core.models import Comment, CommentQuery, Post, PostQuery


class BaseBooruClient(ABC):
    def __init__(self, base_url: str, httpx_client: AsyncClient) -> None:
        self.base_url = base_url
        self.httpx_client = httpx_client

    """List posts."""

    @abstractmethod
    async def post_list(self, query: PostQuery) -> list[Post]: ...

    @abstractmethod
    async def comment_list(self, query: CommentQuery) -> list[Comment]: ...
