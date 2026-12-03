from boorux.engines.danbooru import DanbooruEngine


class Danbooru(DanbooruEngine):
    """Client for interacting with the Danbooru API.

    Powered by `DanbooruEngine`. Danbooru provides full support for posts,
    comments, tags, and pools.

    Notes:
        - Unauthenticated and free users are limited to 2 search tags per query.
          Metatags (e.g. `rating:`, `score`, `id`, and `md5:`) are free and exempt from this limit.
        - Strict rate limiting applies; requests exceeding thresholds will raise
          `RateLimitError` (HTTP 429).
        - Maximum results per page is 200.

    Examples:
        ```python
        async with Danbooru() as client:
            posts = await client.posts.list(tags=["hakurei_reimu"], limit=10)
        ```
    """

    base_url = "https://danbooru.donmai.us"
