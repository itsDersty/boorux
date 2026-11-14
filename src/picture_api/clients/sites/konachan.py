from picture_api.clients.engines.moebooru import BaseMoebooruClient


class Konachan(BaseMoebooruClient):
    """Client for interacting with the Konachan API.

    Defaults to the primary `konachan.com` domain. If `konachan.com` is inaccessible or blocked in your region, you can switch
    to the SFW mirror (`konachan.net`):

    ```python
    async with Konachan(base_url="https://konachan.net") as client:
        ...
    ```
    """

    base_url = "https://konachan.com"
