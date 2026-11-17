from pydantic import AliasChoices, Field

from picture_api.core.models.base import Comment, Post, Tag


class GelbooruPost(Post):
    directory: int | str
    image: str
    change: int
    status: str

    sample: bool = False
    sample_width: int = 0
    sample_height: int = 0

    has_notes: bool = False
    comment_count: int = 0


class GelbooruTag(Tag):
    ambiguous: bool = False


class GelbooruComment(Comment):
    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))
