from boorux.engines.gelbooru import GelbooruEngine


class Safebooru(GelbooruEngine):
    """Client for interacting with the Safebooru API.

    Powered by `GelbooruEngine`. Safebooru is a safe-for-work (SFW) imageboard
    running Gelbooru software.

    Capabilities & Quirks:
        - Supports `posts.list`, `posts.get`, `comments.list`, `tags.list`, and `tags.get`.
        - Does NOT support `comments.get` or post pools (`pools.list`/`pools.get`).

    Examples:
        ```python
        async with Safebooru() as client:
            posts = await client.posts.list(tags=["forest"], limit=10)
        ```
    """

    base_url = "https://safebooru.org"
