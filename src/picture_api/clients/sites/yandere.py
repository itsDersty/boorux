from picture_api.clients.engines.moebooru import BaseMoebooruClient


class Yandere(BaseMoebooruClient):
    """Yande.re client."""

    base_url = "https://yande.re"
