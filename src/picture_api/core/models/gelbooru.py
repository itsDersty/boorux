from datetime import datetime

from picture_api.core.models.base import Post, Tag


class GelbooruPost(Post):
    directory: int | str
    image: str
    change: datetime
    owner: str
    status: str

    sample: bool = False
    sample_width: int = 0
    sample_height: int = 0

    has_notes: bool = False
    comment_count: int = 0


class GelbooruTag(Tag):
    ambiguous: bool = False
