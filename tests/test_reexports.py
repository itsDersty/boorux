"""Regression tests for the public model/query re-exports (#5)."""

from boorux.core.models import (
    DanbooruPost,
    GelbooruPost,
    MoebooruPoolDetail,
    Post,
)
from boorux.core.models import (
    __all__ as models_all,
)
from boorux.core.models.base import Post as DeepPost
from boorux.core.queries import (
    DanbooruPostOrder,
    DanbooruPostQuery,
    PostQuery,
)
from boorux.core.queries import (
    __all__ as queries_all,
)
from boorux.core.queries.danbooru import DanbooruPostQuery as DeepDanbooruPostQuery


def test_models_are_reexported() -> None:
    assert Post is DeepPost
    assert DanbooruPost is not None
    assert GelbooruPost is not None
    assert MoebooruPoolDetail is not None


def test_queries_are_reexported() -> None:
    assert DanbooruPostQuery is DeepDanbooruPostQuery
    assert PostQuery is not None
    assert DanbooruPostOrder is not None


def test_all_lists_cover_reexports() -> None:
    for name in ("Post", "DanbooruPost", "GelbooruPost", "MoebooruPoolDetail"):
        assert name in models_all
    for name in ("PostQuery", "DanbooruPostQuery", "DanbooruPostOrder"):
        assert name in queries_all
