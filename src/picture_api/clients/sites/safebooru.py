from picture_api.clients.engines.gelbooru import BaseGelbooruClient


class SafebooruClient(BaseGelbooruClient):
    """Safebooru.org client."""

    base_url = "https://safebooru.org"
