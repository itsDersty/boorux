from datetime import UTC, datetime
from typing import Any

import pytest
from pydantic import ValidationError

from boorux.core.enums import Rating
from boorux.core.models.base import Post
from boorux.core.models.danbooru import DanbooruPost
from boorux.core.models.moebooru import MoebooruPoolDetail, MoebooruPost


@pytest.mark.parametrize(
    ("raw_rating", "expected"),
    [
        ("g", Rating.GENERAL),
        ("general", Rating.GENERAL),
        ("s", Rating.GENERAL),
        ("safe", Rating.GENERAL),
        ("sensitive", Rating.SENSITIVE),
        ("SENSItive", Rating.SENSITIVE),
        ("q", Rating.QUESTIONABLE),
        ("e", Rating.EXPLICIT),
    ],
)
def test_post_rating_mapping(raw_rating: str, expected: Rating) -> None:
    post = Post(
        id=1,
        height=100,
        width=100,
        rating=raw_rating,
    )
    assert post.rating is expected


def test_post_unknown_rating_raises() -> None:
    with pytest.raises(ValidationError):
        Post(
            id=1,
            height=100,
            width=100,
            rating="invalid_rating",
        )


def test_post_non_str_rating_raises() -> None:
    with pytest.raises(ValidationError):
        Post(
            id=1,
            height=100,
            width=100,
            rating=12345,
        )


@pytest.mark.parametrize(
    ("raw_tags", "expected"),
    [
        ("cirno 2girls something_idk", ["cirno", "2girls", "something_idk"]),
        ([1, "solo"], ["1", "solo"]),
        (None, []),
    ],
)
def test_post_split_tags_values(raw_tags: Any, expected: list[str]) -> None:
    post = Post(
        id=1,
        height=100,
        width=100,
        rating=Rating.GENERAL,
        tags=raw_tags,
    )
    assert post.tags == expected


@pytest.mark.parametrize(
    ("raw_score", "expected"),
    [
        (10, 10),
        (None, 0),
        ("", 0),
    ],
)
def test_post_score_values(raw_score: Any, expected: int) -> None:
    post = Post(
        id=1,
        height=100,
        width=100,
        rating=Rating.GENERAL,
        score=raw_score,
    )
    assert post.score == expected


@pytest.mark.parametrize(
    ("raw_parent_id", "expected"),
    [
        (10, 10),
        ("0", None),
        (0, None),
        ("", None),
    ],
)
def test_post_parent_id_values(raw_parent_id: Any, expected: int | None) -> None:
    post = Post(
        id=1,
        height=100,
        width=100,
        rating=Rating.GENERAL,
        parent_id=raw_parent_id,
    )
    if expected is None:
        assert post.parent_id is None
    else:
        assert post.parent_id == expected


@pytest.mark.parametrize(
    ("raw_rating", "expected"),
    [
        ("g", Rating.GENERAL),
        ("s", Rating.SENSITIVE),
    ],
)
def test_danbooru_post_rating_s_is_sensitive(
    danbooru_post_payload: dict[str, Any], raw_rating: str, expected: Rating
) -> None:
    post = DanbooruPost.model_validate(danbooru_post_payload | {"rating": raw_rating})
    assert post.rating is expected


@pytest.mark.parametrize(
    argnames=("raw_timestamp", "expected"),
    argvalues=[
        (0, None),
        ("0", None),
        ("", None),
        (1234, datetime.fromtimestamp(1234, UTC)),
    ],
)
def test_moebooru_post_zero_timestamps(
    moebooru_post_payload: list[dict[str, Any]],
    raw_timestamp: Any,
    expected: datetime | None,
) -> None:
    post = MoebooruPost.model_validate(
        moebooru_post_payload[0]
        | {
            "last_noted_at": raw_timestamp,
            "last_commented_at": raw_timestamp,
            "updated_at": raw_timestamp,
        }
    )
    if expected is None:
        assert post.last_noted_at is None
        assert post.last_commented_at is None
        assert post.updated_at is None
    else:
        assert post.last_noted_at == expected
        assert post.last_commented_at == expected
        assert post.updated_at == expected


def test_moebooru_pool_post_ids(moebooru_pool_payload: dict[str, Any]) -> None:
    pool = MoebooruPoolDetail.model_validate(moebooru_pool_payload)
    assert pool.post_ids == [
        18930,
        18932,
        18934,
        18937,
        18938,
        18940,
        18942,
        18944,
        18946,
        18948,
        18950,
        18953,
        21649,
        21651,
    ]


@pytest.mark.parametrize(
    ("raw_source", "expected"),
    [
        ("", None),
        (None, None),
        ("https://example.com/a.png", "https://example.com/a.png"),
    ],
)
def test_post_source_empty_string_becomes_none(
    raw_source: Any, expected: str | None
) -> None:
    post = Post(
        id=1,
        height=100,
        width=100,
        rating=Rating.GENERAL,
        source=raw_source,
    )
    assert post.source == expected
