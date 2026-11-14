from picture_api.clients.engines.moebooru import BaseMoebooruClient


class KonachanClient(BaseMoebooruClient):
    """Konachan client."""

    base_url = "https://konachan.com"
    # TODO: .com domain is primary now, i guess that will be better? rating:safe could be applied anyway so why not
