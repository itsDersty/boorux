from datetime import datetime
from typing import Any

from pydantic import AliasChoices, Field, computed_field, field_validator

from boorux.core.models.base import Comment, Pool, Post, Tag


class MoebooruPoolPost(Post):
    """Represent a post embedded inside a Moebooru pool."""

    created_at: datetime
    """Timestamp when the post was created."""

    change: int
    """Change sequence number or changelog ID."""

    uploader_id: int | None = Field(
        default=None, validation_alias=AliasChoices("uploader_id", "creator_id")
    )
    """User ID of the uploader."""

    uploader_name: str = Field(validation_alias=AliasChoices("uploader_name", "author"))
    """Username of the uploader."""

    approver_id: int | None = None
    """User ID of the moderator who approved the post."""

    file_size: int
    """Size of the original media file in bytes."""

    preview_width: int
    """Width of the preview thumbnail in pixels."""

    preview_height: int
    """Height of the preview thumbnail in pixels."""

    actual_preview_width: int
    """Actual rendered width of the preview thumbnail."""

    actual_preview_height: int
    """Actual rendered height of the preview thumbnail."""

    sample_width: int
    """Width of the resized sample image in pixels."""

    sample_height: int
    """Height of the resized sample image in pixels."""

    sample_file_size: int
    """Size of the sample image file in bytes."""

    jpeg_url: str | None = None
    """Direct URL to the high-quality JPEG version of the post."""

    jpeg_width: int | None = None
    """Width of the JPEG image in pixels."""

    jpeg_height: int | None = None
    """Height of the JPEG image in pixels."""

    jpeg_file_size: int | None = None
    """Size of the JPEG image file in bytes."""

    status: str
    """Publication status of the post (e.g., `'active'`)."""

    has_children: bool
    """Whether this post has child posts."""

    is_shown_in_index: bool
    """Whether the post appears on the index/browse pages."""

    is_held: bool
    """Whether the post is held for moderation."""

    last_noted_at: datetime | None = None
    """Timestamp when notes were last added or updated."""

    last_commented_at: datetime | None = None
    """Timestamp of the most recent comment."""

    @field_validator("last_noted_at", "last_commented_at", mode="before")
    @classmethod
    def _validate_zero_timestamp(cls, v: Any) -> Any:
        if v in {0, "0", ""}:
            return None
        return v


class MoebooruPost(MoebooruPoolPost):
    """Represent a full post on Moebooru-based imageboards."""

    updated_at: datetime | None = None
    """Timestamp when the post was last modified, if available."""

    file_ext: str
    """File extension of the media file."""

    is_pending: bool
    """Whether the post is pending moderator approval."""

    is_rating_locked: bool
    """Whether the content rating is locked from editing."""

    is_note_locked: bool
    """Whether image notes are locked from editing."""

    @field_validator("updated_at", mode="before")
    @classmethod
    def _validate_zero_updated_at_timestamp(cls, v: Any) -> Any:
        if v in {0, "0", ""}:
            return None
        return v


class MoebooruComment(Comment):
    """Represent a user comment on a Moebooru post."""

    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))
    """Username of the comment author."""


class MoebooruTag(Tag):
    """Represent a tag on a Moebooru-based imageboard."""

    ambiguous: bool = False
    """Whether the tag has multiple meanings and requires disambiguation."""


class MoebooruPool(Pool):
    """Represent a post pool on a Moebooru-based imageboard."""

    user_id: int
    """User ID of the pool creator."""

    is_public: bool
    """Whether the pool can be edited by any user."""

    post_count: int
    """Total number of posts included in the pool."""


class MoebooruPoolDetail(MoebooruPool):
    """Represent a detailed Moebooru pool including its contained posts."""

    posts: list[MoebooruPoolPost] = Field(default_factory=list)
    """List of posts belonging to this pool."""

    @computed_field
    @property
    def post_ids(self) -> list[int]:  # post_ids field like in Danbooru
        """List of post IDs in the pool."""
        return [post.id for post in self.posts]
