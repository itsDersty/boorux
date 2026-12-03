from boorux.engines.moebooru import MoebooruEngine


class Sakugabooru(MoebooruEngine):
    """Client for interacting with the Sakugabooru API.

    Powered by `MoebooruEngine`. Sakugabooru is dedicated to indexing animation
    clips and key animation (sakuga). Supports posts, comments, tags, and pools.

    Examples:
        ```python
        async with Sakugabooru() as client:
            posts = await client.posts.list(tags=["effects"], limit=10)
        ```
    """

    base_url = "https://www.sakugabooru.com"
    password_salt = "er@!$rjiajd0$!dkaopc350!Y%)"  # ruff: ignore[hardcoded-password-string]
