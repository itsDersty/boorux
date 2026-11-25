from collections.abc import Sequence
from typing import ClassVar, Unpack

from boorux.core.enums import Rating
from boorux.core.models.danbooru import (
    DanbooruComment,
    DanbooruPool,
    DanbooruPost,
    DanbooruTag,
)
from boorux.core.queries.danbooru import (
    DanbooruCommentQuery,
    DanbooruPoolQuery,
    DanbooruPostQuery,
    DanbooruTagQuery,
)
from boorux.engines.base import BaseBooruEngine


class DanbooruEngine(BaseBooruEngine):
    """Engine for interacting with Danbooru-based imageboards."""

    rating_names: ClassVar = {
        Rating.GENERAL: "general",
        Rating.SENSITIVE: "sensitive",
        Rating.QUESTIONABLE: "questionable",
        Rating.EXPLICIT: "explicit",
    }

    async def post_list(
        self, **query: Unpack[DanbooruPostQuery]
    ) -> Sequence[DanbooruPost]:
        """Fetch a list of posts matching search tags and filters.

        Danbooru limits unauthenticated users to searching at most 2 tags
        simultaneously (3 tags for free accounts). System metatags
        (such as `rating:`, `score`, `id`, and `md5:`) are exempt from this limit.
        Results are capped at 200 posts per page. Cursor pagination can be
        performed using `before_id` or `after_id`.

        Args:
            **query: Query parameters matching `DanbooruPostQuery`.

        Returns:
            A sequence of `DanbooruPost` objects matching the search criteria.

        Raises:
            APIError: If the server returns an unexpected error.
        """
        page: int | str | None = query.get("page")
        if (before_id := query.get("before_id")) is not None:
            page = f"b{before_id}"
        elif (after_id := query.get("after_id")) is not None:
            page = f"a{after_id}"

        return await self._get_json(
            "/posts.json",
            model=Sequence[DanbooruPost],
            params={
                "tags": self._build_tags(
                    tags=query.get("tags"),
                    rating=query.get("rating"),
                    metatags={"md5": query.get("md5"), "order": query.get("order")},
                ),
                "limit": query.get("limit"),
                "page": page,
            },
        )

    async def post_get(self, post_id: int) -> DanbooruPost:
        """Fetch a single post by its ID.

        Args:
            post_id: Unique numeric identifier of the post.

        Returns:
            The requested `DanbooruPost`.

        Raises:
            NotFoundError: If no post with the given `post_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(f"/posts/{post_id}.json", model=DanbooruPost)

    async def comment_list(
        self, **query: Unpack[DanbooruCommentQuery]
    ) -> Sequence[DanbooruComment]:
        """Fetch a list of comments matching query filters.

        Args:
            **query: Query parameters matching `DanbooruCommentQuery`.

        Returns:
            A sequence of `DanbooruComment` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/comments.json",
            model=Sequence[DanbooruComment],
            params={
                "group_by": "comment",
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[post_id]": query.get("post_id"),
                "search[score]": query.get("score"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[body]": query.get("body"),
                "search[creator_id]": query.get("creator_id"),
                "search[creator_name]": query.get("creator_name"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[is_sticky]": query.get("is_sticky"),
                "search[is_edited]": query.get("is_edited"),
                "search[do_not_bump_post]": query.get("do_not_bump_post"),
                "search[order]": query.get("order"),
            },
        )

    async def comment_get(self, comment_id: int) -> DanbooruComment:
        """Fetch a single comment by its ID.

        Args:
            comment_id: Unique numeric identifier of the comment.

        Returns:
            The requested `DanbooruComment`.

        Raises:
            NotFoundError: If no comment with the given `comment_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            f"/comments/{comment_id}.json", model=DanbooruComment
        )

    async def tag_list(
        self, **query: Unpack[DanbooruTagQuery]
    ) -> Sequence[DanbooruTag]:
        """Fetch a list of tags matching search criteria.

        Wildcard searches via `name_matches` require an asterisk `*`
        (e.g., `'*touhou*'` or `'cat_*'`).

        Args:
            **query: Query parameters matching `DanbooruTagQuery`.

        Returns:
            A sequence of `DanbooruTag` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/tags.json",
            model=Sequence[DanbooruTag],
            params={
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[category]": query.get("category"),
                "search[post_count]": query.get("post_count"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[name_matches]": query.get("name_matches"),
                "search[name_or_alias_matches]": query.get("name_or_alias_matches"),
                "search[fuzzy_name_matches]": query.get("fuzzy_name_matches"),
                "search[hide_empty]": query.get("hide_empty"),
                "search[is_deprecated]": query.get("is_deprecated"),
                "search[order]": query.get("order"),
            },
        )

    async def tag_get(self, tag_id: int) -> DanbooruTag:
        """Fetch a single tag by its ID.

        Args:
            tag_id: Unique numeric identifier of the tag.

        Returns:
            The requested `DanbooruTag`.

        Raises:
            NotFoundError: If no tag with the given `tag_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(f"/tags/{tag_id}.json", model=DanbooruTag)

    async def pool_list(
        self, **query: Unpack[DanbooruPoolQuery]
    ) -> Sequence[DanbooruPool]:
        """Fetch a list of post pools matching search criteria.

        Args:
            **query: Query parameters matching `DanbooruPoolQuery`.

        Returns:
            A sequence of `DanbooruPool` objects.

        Raises:
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(
            "/pools.json",
            model=Sequence[DanbooruPool],
            params={
                "limit": query.get("limit"),
                "page": query.get("page"),
                "search[id]": query.get("id"),
                "search[name_contains]": query.get("name_contains"),
                "search[created_at]": query.get("created_at"),
                "search[updated_at]": query.get("updated_at"),
                "search[name]": query.get("name"),
                "search[description]": query.get("description"),
                "search[post_tags_match]": query.get("post_tags_match"),
                "search[category]": query.get("category"),
                "search[is_deleted]": query.get("is_deleted"),
                "search[order]": query.get("order"),
            },
        )

    async def pool_get(self, pool_id: int) -> DanbooruPool:
        """Fetch a single pool by its ID.

        Args:
            pool_id: Unique numeric identifier of the pool.

        Returns:
            The requested `DanbooruPool`, containing its associated `post_ids`.

        Raises:
            NotFoundError: If no pool with the given `pool_id` is found.
            APIError: If the server returns an unexpected error response.
        """
        return await self._get_json(f"/pools/{pool_id}.json", model=DanbooruPool)
