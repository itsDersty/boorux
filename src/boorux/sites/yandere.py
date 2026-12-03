from boorux.engines.moebooru import MoebooruEngine


class Yandere(MoebooruEngine):
    """Client for interacting with the Yande.re API.

    Powered by `MoebooruEngine`. Yande.re indexes high-resolution anime scans
    and artwork. Supports posts, comments, tags, and pools.

    Examples:
        ```python
        async with Yandere() as client:
            posts = await client.posts.list(tags=["forest"], limit=10)
        ```
    """

    base_url = "https://yande.re"
    password_salt = "choujin-steiner"  # ruff: ignore[hardcoded-password-string]
