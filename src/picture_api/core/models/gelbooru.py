from datetime import datetime

from pydantic import AliasChoices, Field

from picture_api.core.models.base import Comment, Post, Tag


class GelbooruPost(Post):
    directory: int | str
    image: str
    status: str

    updated_at: datetime = Field(validation_alias=AliasChoices("updated_at", "change"))
    uploader_name: str = Field(validation_alias=AliasChoices("uploader_name", "owner"))

    sample: bool = False
    sample_width: int = 0
    sample_height: int = 0

    has_notes: bool = False
    comment_count: int = 0


class GelbooruTag(Tag):
    ambiguous: bool = False


class GelbooruComment(Comment):
    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))
