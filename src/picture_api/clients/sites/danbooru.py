from picture_api.clients.engines.danbooru import BaseDanbooruClient


class Danbooru(BaseDanbooruClient):
    """Danbooru client."""

    base_url = "https://danbooru.donmai.us"
