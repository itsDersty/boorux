from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.core.enums import Rating
from boorux.core.exceptions import NotFoundError
from boorux.core.models.moebooru import (
    MoebooruComment,
    MoebooruPool,
    MoebooruPoolDetail,
    MoebooruPost,
    MoebooruTag,
)
from boorux.core.queries.base import (
    CommentQuery,
    PoolQuery,
)
from boorux.core.queries.moebooru import (
    MoebooruPoolDetailQuery,
    MoebooruPostQuery,
    MoebooruTagQuery,
)
from boorux.engines.base import BaseBooruEngine


class MoebooruEngine(BaseBooruEngine):
    """Engine for interacting with Moebooru-based imageboards."""

    rating_names: ClassVar = {
        Rating.GENERAL: "safe",
        Rating.SENSITIVE: "safe",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(
        self, **query: Unpack[MoebooruPostQuery]
    ) -> Sequence[MoebooruPost]:
        """Fetch a list of posts matching search tags and filters.

        Args:
            **query: Query parameters matching `MoebooruPostQuery`.

        Returns:
            A sequence of `MoebooruPost` objects matching the search criteria.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/post.json",
            model=Sequence[MoebooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={"md5": query.get("md5"), "order": query.get("order")},
                ),
                "limit": query.get("limit"),
                "page": query.get("page"),
            },
        )

    async def post_get(self, post_id: int) -> MoebooruPost:
        """Fetch a single post by its ID.

        Args:
            post_id: Unique numeric identifier of the post.

        Returns:
            The requested `MoebooruPost`.

        Raises:
            NotFoundError: If no post with the given `post_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        posts = await self._get_json(
            "/post.json", params={"tags": f"id:{post_id}"}, model=Sequence[MoebooruPost]
        )
        if not posts:
            raise NotFoundError(f"Post #{post_id} wasn't found!")
        return posts[0]

    async def comment_list(
        self, **query: Unpack[CommentQuery]
    ) -> Sequence[MoebooruComment]:
        """Fetch a list of comments matching the query filters.

        Args:
            **query: Query parameters matching `CommentQuery`.

        Returns:
            A sequence of `MoebooruComment` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/comment.json",
            model=Sequence[MoebooruComment],
            params={"post_id": query.get("post_id")},
        )

    async def comment_get(self, comment_id: int) -> MoebooruComment:
        """Fetch a single comment by its ID.

        Args:
            comment_id: Unique numeric identifier of the comment.

        Returns:
            The requested `MoebooruComment`.

        Raises:
            NotFoundError: If no comment with the given `comment_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/comment/show.json", model=MoebooruComment, params={"id": comment_id}
        )

    async def tag_list(
        self, **query: Unpack[MoebooruTagQuery]
    ) -> Sequence[MoebooruTag]:
        """Fetch a list of tags matching search criteria.

        Args:
            **query: Query parameters matching `MoebooruTagQuery`.

        Returns:
            A sequence of `MoebooruTag` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/tag.json",
            model=Sequence[MoebooruTag],
            params={
                "id": query.get("id"),
                "limit": query.get("limit"),
                "page": query.get("page"),
                "order": query.get("order"),
                "after_id": query.get("after_id"),
                "name": query.get("name_matches"),
            },
        )

    async def tag_get(self, tag_id: int) -> MoebooruTag:
        """Fetch a single tag by its ID.

        Args:
            tag_id: Unique numeric identifier of the tag.

        Returns:
            The requested `MoebooruTag`.

        Raises:
            NotFoundError: If no tag with the given `tag_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        tags = await self._get_json(
            "/tag.json", params={"id": tag_id}, model=Sequence[MoebooruTag]
        )
        if not tags:
            raise NotFoundError(f"Tag #{tag_id} wasn't found!")
        return tags[0]

    async def pool_list(self, **query: Unpack[PoolQuery]) -> Sequence[MoebooruPool]:
        """Fetch a list of post pools matching search criteria.

        Args:
            **query: Query parameters matching `PoolQuery`.

        Returns:
            A sequence of `MoebooruPool` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/pool.json",
            model=Sequence[MoebooruPool],
            params={
                "query": query.get("name_contains"),
                "page": query.get("page"),
            },
        )

    async def pool_get(
        self, pool_id: int, **query: Unpack[MoebooruPoolDetailQuery]
    ) -> MoebooruPoolDetail:
        """Fetch detailed information and posts for a pool by its ID.

        Args:
            pool_id: Unique numeric identifier of the pool.
            **query: Query parameters matching `MoebooruPoolDetailQuery`.

        Returns:
            The requested `MoebooruPoolDetail` object with nested post objects.

        Raises:
            NotFoundError: If no pool with the given `pool_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/pool/show.json",
            model=MoebooruPoolDetail,
            params={
                "id": pool_id,
                "page": query.get("page"),
            },
        )
