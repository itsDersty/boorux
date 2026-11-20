from datetime import datetime
from typing import Any

from pydantic import AliasChoices, Field, computed_field, field_validator

from boorux.core.models.base import Comment, Pool, Post, Tag


class MoebooruPoolPost(Post):
    created_at: datetime
    change: int

    uploader_id: int | None = Field(
        default=None, validation_alias=AliasChoices("uploader_id", "creator_id")
    )
    uploader_name: str = Field(validation_alias=AliasChoices("uploader_name", "author"))
    approver_id: int | None = None

    file_size: int

    preview_width: int
    preview_height: int
    actual_preview_width: int
    actual_preview_height: int

    sample_width: int
    sample_height: int
    sample_file_size: int

    jpeg_url: str | None = None
    jpeg_width: int | None = None
    jpeg_height: int | None = None
    jpeg_file_size: int | None = None

    status: str
    has_children: bool
    is_shown_in_index: bool
    is_held: bool

    last_noted_at: datetime | None = None
    last_commented_at: datetime | None = None

    @field_validator("last_noted_at", "last_commented_at", mode="before")
    @classmethod
    def _validate_zero_timestamp(cls, v: Any) -> Any:
        if v in {0, "0", ""}:
            return None
        return v


class MoebooruPost(MoebooruPoolPost):
    updated_at: datetime | None
    file_ext: str  # TODO: file_ext can be moved to Base post schema, just computing it from file_url
    is_pending: bool
    is_rating_locked: bool
    is_note_locked: bool

    @field_validator("updated_at", mode="before")
    @classmethod
    def _validate_zero_timestamp(cls, v: Any) -> Any:
        if v in {0, "0", ""}:
            return None
        return v


class MoebooruComment(Comment):
    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))


class MoebooruTag(Tag):
    ambiguous: bool = False


class MoebooruPool(Pool):
    user_id: int
    is_public: bool
    post_count: int


class MoebooruPoolDetail(MoebooruPool):
    posts: list[MoebooruPoolPost] = Field(default_factory=list)

    @computed_field
    @property
    def post_ids(self) -> list[int]:  # post_ids field like in Danbooru
        return [post.id for post in self.posts]
