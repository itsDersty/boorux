from boorux.engines.gelbooru import GelbooruEngine


class Safebooru(GelbooruEngine):
    """Client for interacting with the Safebooru API.

    Powered by `GelbooruEngine`. Safebooru is a safe-for-work (SFW) imageboard
    running Gelbooru software.

    Capabilities & Quirks:
        - Supports `post_list`, `post_get`, `comment_list`, `tag_list`, and `tag_get`.
        - Does NOT support `comment_get` or post pools (`pool_list`/`pool_get`).

    Examples:
        ```python
        async with Safebooru() as client:
            posts = await client.post_list(tags=["scenery"], limit=10)
        ```
    """

    base_url = "https://safebooru.org"
