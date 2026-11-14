from picture_api.clients.engines.danbooru import BaseDanbooruClient


class DanbooruClient(BaseDanbooruClient):
    """Danbooru client."""

    base_url = "https://danbooru.donmai.us"
