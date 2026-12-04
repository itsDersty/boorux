from collections.abc import Sequence
from functools import cached_property
from typing import ClassVar, Unpack

import httpx
from typing_extensions import deprecated

from boorux.core.auth import GelbooruAuth
from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.gelbooru import GelbooruComment, GelbooruPost, GelbooruTag
from boorux.core.queries.base import (
    CommentQuery,
)
from boorux.core.queries.gelbooru import (
    GelbooruPostOrder,
    GelbooruPostQuery,
    GelbooruTagQuery,
)
from boorux.engines.base import (
    BaseBooruEngine,
    _BasePostsResource,
    _BaseResource,
    _QueryAuth,
)


class GelbooruPostsResource(_BasePostsResource):
    """Resource for searching and retrieving posts."""

    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    @staticmethod
    def _process_order(order: GelbooruPostOrder | None) -> str | None:
        if not order:
            return None
        return order.replace("_", ":")

    async def list(self, **query: Unpack[GelbooruPostQuery]) -> Sequence[GelbooruPost]:
        """Fetch a list of posts matching search tags and filters.

        Args:
            **query: Query parameters matching `GelbooruPostQuery`.

        Returns:
            A sequence of `GelbooruPost` objects matching the search criteria.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._req.get_json(
            "/index.php",
            model=Sequence[GelbooruPost],
            params={
                "page": "dapi",
                "s": "post",
                "q": "index",
                "json": 1,
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={
                        "md5": query.get("md5"),
                        "sort": self._process_order(query.get("order")),
                    },
                ),
                "limit": query.get("limit"),
                "pid": max(0, query.get("page", 1) - 1),
            },
        )

    async def get(self, post_id: int) -> GelbooruPost:
        """Fetch a single post by its ID.

        Args:
            post_id: Unique numeric identifier of the post.

        Returns:
            The requested `GelbooruPost`.

        Raises:
            NotFoundError: If no post with the given `post_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        posts = await self._req.get_json(
            "/index.php",
            model=Sequence[GelbooruPost],
            params={
                "page": "dapi",
                "s": "post",
                "q": "index",
                "json": 1,
                "id": post_id,
            },
        )
        if not posts:
            raise NotFoundError(f"Post #{post_id} wasn't found!")
        return posts[0]


class GelbooruCommentsResource(_BaseResource):
    """Resource for retrieving post comments."""

    async def list(self, **query: Unpack[CommentQuery]) -> Sequence[GelbooruComment]:
        """Fetch a list of comments for a post.

        Args:
            **query: Query parameters matching `CommentQuery`.

        Returns:
            A sequence of `GelbooruComment` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._req.get_xml(
            "/index.php",
            model=Sequence[GelbooruComment],
            params={
                "page": "dapi",
                "s": "comment",
                "q": "index",
                "post_id": query.get("post_id"),
            },
        )

    # NOTE: gelbooru engine doesn't support comments.get!


class GelbooruTagsResource(_BaseResource):
    """Resource for searching and retrieving tags."""

    @staticmethod
    def _process_wildcard(text: str | None) -> str | None:
        if text is None:
            return None

        text = text.replace("*", "%")
        if not text.startswith("%") and not text.endswith("%"):
            # Check the next comments for details
            text = f"%{text}%"
        return text
        # NOTE: thats such a weird API behaviour
        # 'reimu' or 'reimu%' -> tags that starts with 'reimu' substring
        # '%reimu' or '%reimu%' -> tags that contains 'reimu' substring inside
        # That's obvious - if user wants to get tags starting with 'reimu' it will type 'reimu*'
        # If wants to get any position - 'reimu' or '*reimu*'
        # If wants to end with this substring -> '*reimu' -- BUT THAT DOESN'T WORK!

    async def list(self, **query: Unpack[GelbooruTagQuery]) -> Sequence[GelbooruTag]:
        # NOTE: look for gelbooru.com's API documentation instead. Safebooru's one is too outdated!
        # Safebooru - gelbooru0.2.0; Gelbooru - gelbooru0.2.5, theres some api differences
        """Fetch a list of tags matching search criteria.

        Args:
            **query: Query parameters matching `GelbooruTagQuery`.

        Returns:
            A sequence of `GelbooruTag` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._req.get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "id": query.get("id"),
                "name": query.get("name"),
                "name_pattern": self._process_wildcard(query.get("name_matches")),
                "limit": query.get("limit"),
            },
        )

    async def get(self, tag_id: int) -> GelbooruTag:
        """Fetch a single tag by its ID.

        Args:
            tag_id: Unique numeric identifier of the tag.

        Returns:
            The requested `GelbooruTag`.

        Raises:
            NotFoundError: If no tag with the given `tag_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        tags = await self._req.get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "id": tag_id,
            },
        )
        if not tags:
            raise NotFoundError(f"Tag #{tag_id} wasn't found!")
        return tags[0]


class GelbooruEngine(BaseBooruEngine[GelbooruAuth]):
    """Engine for interacting with Gelbooru-based imageboards."""

    @cached_property
    def posts(self) -> GelbooruPostsResource:
        """Resource for searching and retrieving posts."""
        return GelbooruPostsResource(self._requester)

    @cached_property
    def comments(self) -> GelbooruCommentsResource:
        """Resource for retrieving post comments."""
        return GelbooruCommentsResource(self._requester)

    @cached_property
    def tags(self) -> GelbooruTagsResource:
        """Resource for searching and retrieving tags."""
        return GelbooruTagsResource(self._requester)

    @classmethod
    def _resolve_auth(
        cls,
        auth: GelbooruAuth,
    ) -> httpx.Auth:
        return _QueryAuth({"user_id": auth.user_id, "api_key": auth.secret})

    @deprecated("Use `client.posts.list()` instead. Scheduled for removal in v0.3.0.")
    async def post_list(  # ruff: ignore[undocumented-public-method]
        self, **query: Unpack[GelbooruPostQuery]
    ) -> Sequence[GelbooruPost]:
        return await self.posts.list(**query)

    @deprecated("Use `client.posts.get()` instead. Scheduled for removal in v0.3.0.")
    async def post_get(self, post_id: int) -> GelbooruPost:  # ruff: ignore[undocumented-public-method]
        return await self.posts.get(post_id)

    @deprecated(
        "Use `client.comments.list()` instead. Scheduled for removal in v0.3.0."
    )
    async def comment_list(  # ruff: ignore[undocumented-public-method]
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[GelbooruComment]:
        return await self.comments.list(**query)

    # NOTE: gelbooru engine doesn't support comment_get!

    @deprecated("Use `client.tags.list()` instead. Scheduled for removal in v0.3.0.")
    async def tag_list(  # ruff: ignore[undocumented-public-method]
        self, **query: Unpack[GelbooruTagQuery]
    ) -> Sequence[GelbooruTag]:
        return await self.tags.list(**query)

    @deprecated("Use `client.tags.get()` instead. Scheduled for removal in v0.3.0.")
    async def tag_get(self, tag_id: int) -> GelbooruTag:  # ruff: ignore[undocumented-public-method]
        return await self.tags.get(tag_id)
