from boorux.engines.moebooru import MoebooruEngine


class Konachan(MoebooruEngine):
    """Client for interacting with the Konachan API.

    Powered by `MoebooruEngine`. Defaults to the primary `konachan.com` domain.
    If `konachan.com` is inaccessible or blocked in your region, you can switch
    to the SFW mirror (`konachan.net`). Supports posts, comments, tags, and pools.

    Examples:
        ```python
        async with Konachan(base_url="https://konachan.net") as client:
            posts = await client.posts.list(tags=["forest"], limit=10)
        ```
    """

    base_url = "https://konachan.com"
    password_salt = "So-I-Heard-You-Like-Mupkids-?"  # ruff: ignore[hardcoded-password-string]
