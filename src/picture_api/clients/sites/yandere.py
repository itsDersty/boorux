from picture_api.clients.engines.moebooru import BaseMoebooruClient


class YandereClient(BaseMoebooruClient):
    """Yande.re client."""

    base_url = "https://yande.re"
