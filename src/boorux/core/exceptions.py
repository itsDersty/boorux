class BooruXError(Exception):
    pass


class NotFoundError(BooruXError): ...


class APIError(BooruXError):
    status_code: int
    url: str

    def __init__(self, *, status_code: int, url: str) -> None:
        self.status_code = status_code
        self.url = url
        super().__init__(f"API Error ({status_code}) - {url}")


class RateLimitError(APIError): ...


class CloudflareChallengeError(APIError): ...


class AuthenticationError(APIError): ...
