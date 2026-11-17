from datetime import datetime

from pydantic import AliasChoices, Field, computed_field

from picture_api.core.models.base import Comment, Pool, Post, Tag


class MoebooruPost(Post):
    created_at: datetime
    change: int

    uploader_id: int | None = Field(
        default=None, validation_alias=AliasChoices("uploader_id", "creator_id")
    )
    uploader_name: str = Field(validation_alias=AliasChoices("uploader_name", "author"))
    approver_id: int | None = None

    file_size: int
    file_ext: str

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
    is_pending: bool
    is_held: bool
    is_rating_locked: bool
    is_note_locked: bool

    last_noted_at: datetime | None = None
    last_commented_at: datetime | None = None
    # TODO: maybe add None validation when value=0? For both


class MoebooruComment(Comment):
    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))


class MoebooruTag(Tag):
    ambiguous: bool = False


class MoebooruPoolDetail(Pool):
    posts: list[MoebooruPost] = Field(default_factory=list)

    @computed_field
    @property
    def post_ids(self) -> list[int]:  # post_ids field like in Danbooru
        return [post.id for post in self.posts]
