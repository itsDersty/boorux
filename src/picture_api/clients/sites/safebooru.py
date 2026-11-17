from picture_api.clients.engines.gelbooru import GelbooruEngine


class Safebooru(GelbooruEngine):
    """Safebooru.org client."""

    base_url = "https://safebooru.org"
