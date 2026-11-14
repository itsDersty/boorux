from picture_api.clients.engines.moebooru import BaseMoebooruClient


class SakugabooruClient(BaseMoebooruClient):
    """Sakugabooru client."""

    base_url = "https://www.sakugabooru.com"
