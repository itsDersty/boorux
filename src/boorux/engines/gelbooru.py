from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.gelbooru import GelbooruComment, GelbooruPost, GelbooruTag
from boorux.core.queries.base import (
    CommentQuery,
    TagQuery,
)
from boorux.core.queries.gelbooru import GelbooruPostOrder, GelbooruPostQuery
from boorux.engines.base import BaseBooruEngine


class GelbooruEngine(BaseBooruEngine):
    """Engine for interacting with Gelbooru-based imageboards."""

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

    async def post_list(
        self, **query: Unpack[GelbooruPostQuery]
    ) -> Sequence[GelbooruPost]:
        """Fetch a list of posts matching search tags and filters.

        Args:
            **query: Query parameters matching `GelbooruPostQuery`.

        Returns:
            A sequence of `GelbooruPost` objects matching the search criteria.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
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

    async def post_get(self, post_id: int) -> GelbooruPost:
        """Fetch a single post by its ID.

        Args:
            post_id: Unique numeric identifier of the post.

        Returns:
            The requested `GelbooruPost`.

        Raises:
            NotFoundError: If no post with the given `post_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        posts = await self._get_json(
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

    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[GelbooruComment]:
        """Fetch a list of comments for a post.

        Args:
            **query: Query parameters matching `CommentQuery`.

        Returns:
            A sequence of `GelbooruComment` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruComment],
            params={
                "page": "dapi",
                "s": "comment",
                "q": "index",
                "post_id": query.get("post_id"),
            },
        )

    # NOTE: gelbooru engine doesn't support comment_get!

    async def tag_list(self, **query: Unpack[TagQuery]) -> Sequence[GelbooruTag]:
        # TODO: Thought about deleting this method here, but found out that safebooru actually supports many other parameters
        # i will look for gelbooru.com's API documentation instead. Safebooru's one is too outdated
        # NOTE: Safebooru - gelbooru0.2.0; Gelbooru - gelbooru0.2.5
        """Fetch a list of tags matching search criteria.

        Args:
            **query: Query parameters matching `TagQuery`.

        Returns:
            A sequence of `GelbooruTag` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_xml(
            "/index.php",
            model=Sequence[GelbooruTag],
            params={
                "page": "dapi",
                "s": "tag",
                "q": "index",
                "id": query.get("id"),
                "limit": query.get("limit"),
            },
        )

    async def tag_get(self, tag_id: int) -> GelbooruTag:
        """Fetch a single tag by its ID.

        Args:
            tag_id: Unique numeric identifier of the tag.

        Returns:
            The requested `GelbooruTag`.

        Raises:
            NotFoundError: If no tag with the given `tag_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        tags = await self._get_xml(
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
