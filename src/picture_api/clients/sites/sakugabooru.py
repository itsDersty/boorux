from picture_api.clients.engines.moebooru import BaseMoebooruClient


class Sakugabooru(BaseMoebooruClient):
    """Sakugabooru client."""

    base_url = "https://www.sakugabooru.com"
