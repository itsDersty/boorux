class BooruXError(Exception):
    """Base exception class for all BooruX errors."""


class NotFoundError(BooruXError):
    """Raised when a requested resource is not found."""


class APIError(BooruXError):
    """Raised when an API request returns an unsuccessful HTTP status code."""

    status_code: int
    """HTTP status code returned by the server."""

    url: str
    """Target URL of the failed request."""

    def __init__(self, *, status_code: int, url: str) -> None:
        self.status_code = status_code
        self.url = url
        super().__init__(f"API Error ({status_code}) - {url}")


class RateLimitError(APIError):
    """Raised when requests exceed the server rate limit (HTTP 429)."""


class CloudflareChallengeError(APIError):
    """Raised when Cloudflare blocks a request with a challenge or CAPTCHA page."""


class AuthenticationError(APIError):
    """Raised when access is unauthorized or forbidden (HTTP 401 or 403)."""
