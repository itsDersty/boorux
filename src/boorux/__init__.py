from .clients.sites import *  # ruff: ignore[undefined-local-with-import-star]
from .clients.sites import __all__ as sites_all
from .core.enums import Rating

__all__ = ["Rating", *list(sites_all)]  # ruff: ignore[invalid-all-object]
# TODO: Idk what will be library's name. I guess 'boorux', 'booru-api'
# TODO: add select = ["ALL"] in pyproject.toml
