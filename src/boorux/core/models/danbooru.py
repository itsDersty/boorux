from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from boorux.core.enums import Rating
from boorux.core.models.base import Comment, Pool, Post, Tag, TagList


class DanbooruMediaVariant(BaseModel):
    """Represent a specific resolution or format variant of a Danbooru media asset."""

    type: str
    """Variant type or resolution label (e.g., `'original'`, `'sample'`)."""

    url: str
    """Direct URL to the media variant file."""

    width: int
    """Width of the media variant in pixels."""

    height: int
    """Height of the media variant in pixels."""

    file_ext: str
    """File extension of the variant (e.g., `'jpg'`, `'webp'`)."""


class DanbooruMediaAsset(BaseModel):
    """Represent technical media asset metadata on Danbooru."""

    id: int
    """Unique numeric identifier of the media asset."""

    created_at: datetime
    """Timestamp when the asset was created."""

    updated_at: datetime
    """Timestamp when the asset was last updated."""

    md5: str | None = None
    """MD5 hash of the original media file."""

    file_ext: str
    """File extension of the original media."""

    file_size: int
    """Size of the original media file in bytes."""

    image_width: int
    """Width of the original media in pixels."""

    image_height: int
    """Height of the original media in pixels."""

    duration: float | None = None
    """Duration in seconds for animated media or video files."""

    status: str
    """Processing status of the asset (e.g., `'active'`)."""

    file_key: str | None = None
    """Internal storage key for the file."""

    is_public: bool
    """Whether the media asset is publicly viewable."""

    pixel_hash: str | None = None
    """Perceptual hash or pixel hash for duplicate detection."""

    variants: list[DanbooruMediaVariant] = Field(default_factory=list)
    """Available media variants and converted dimensions."""


class DanbooruPost(Post):
    """Represent a Danbooru imageboard post.

    Unlike the base post model, Danbooru interprets rating `'s'` as `Rating.SENSITIVE`
    rather than safe/general.
    """

    created_at: datetime
    """Timestamp when the post was uploaded."""

    updated_at: datetime
    """Timestamp when the post was last modified."""

    uploader_id: int
    """User ID of the uploader."""

    approver_id: int | None = None
    """User ID of the moderator who approved the post."""

    pixiv_id: int | None = None
    """Pixiv illustration ID if sourced from Pixiv."""

    file_ext: str
    """File extension of the media file."""

    file_size: int
    """Size of the media file in bytes."""

    fav_count: int
    """Number of users who favorited this post."""

    up_score: int
    """Number of positive upvotes."""

    down_score: int
    """Number of negative downvotes."""

    tags_general: TagList = Field(
        default_factory=list, validation_alias="tag_string_general"
    )
    """General descriptive tags."""

    tags_artist: TagList = Field(
        default_factory=list, validation_alias="tag_string_artist"
    )
    """Artist and illustrator tags."""

    tags_copyright: TagList = Field(
        default_factory=list, validation_alias="tag_string_copyright"
    )
    """Copyright, series, or franchise tags."""

    tags_character: TagList = Field(
        default_factory=list, validation_alias="tag_string_character"
    )
    """Character name tags."""

    tags_meta: TagList = Field(default_factory=list, validation_alias="tag_string_meta")
    """Metadata and technical tags."""

    tag_count: int
    """Total number of tags on the post."""

    tag_count_general: int
    """Count of general tags."""

    tag_count_artist: int
    """Count of artist tags."""

    tag_count_character: int
    """Count of character tags."""

    tag_count_copyright: int
    """Count of copyright tags."""

    tag_count_meta: int
    """Count of meta tags."""

    has_children: bool
    """Whether this post has child posts."""

    has_active_children: bool
    """Whether this post has active (non-deleted) child posts."""

    has_visible_children: bool
    """Whether this post has visible child posts."""

    has_large: bool
    """Whether a high-resolution sample image exists."""

    is_pending: bool
    """Whether the post is pending moderator approval."""

    is_flagged: bool
    """Whether the post has been flagged for deletion."""

    is_deleted: bool
    """Whether the post has been soft-deleted."""

    is_banned: bool
    """Whether the post is banned from public view."""

    bit_flags: int
    """Raw integer bitfield representing system flags."""

    last_comment_bumped_at: datetime | None = None
    """Timestamp of the last comment that bumped this post."""

    last_noted_at: datetime | None = None
    """Timestamp when image notes were last added or updated."""

    last_commented_at: datetime | None = None
    """Timestamp of the most recent comment."""

    media_asset: DanbooruMediaAsset
    """Detailed media asset metadata and image variants."""

    @field_validator("rating", mode="before")
    @classmethod
    def _validate_rating(cls, raw_rating: Any) -> Rating:
        # 's' stands for Sensitive, not 'safe' here
        if isinstance(raw_rating, str) and raw_rating.lower() == "s":
            return Rating.SENSITIVE
        return raw_rating


class DanbooruComment(Comment):
    """Represent a user comment on a Danbooru post."""

    score: int
    """Net score of the comment."""

    is_deleted: bool
    """Whether the comment has been deleted."""

    is_sticky: bool
    """Whether the comment is pinned to the top."""

    do_not_bump_post: bool
    """Whether the comment was posted without bumping the post."""

    updater_id: int
    """User ID of the person who last edited the comment."""

    updated_at: datetime
    """Timestamp when the comment was last edited."""


class DanbooruTag(Tag):
    """Represent a Danbooru tag with metadata and wiki keywords."""

    created_at: datetime
    """Timestamp when the tag was first created."""

    updated_at: datetime
    """Timestamp when the tag was last updated."""

    is_deprecated: bool
    """Whether the tag has been marked as deprecated."""

    words: list[str] = Field(default_factory=list)
    """Search keywords and word tokens associated with the tag."""


class DanbooruPool(Pool):
    """Represent a Danbooru post pool or collection."""

    is_active: bool
    """Whether the pool is currently active."""

    is_deleted: bool
    """Whether the pool has been deleted."""

    post_ids: list[int] = Field(default_factory=list)
    """Ordered list of post IDs included in this pool."""

    post_count: int
    """Total number of posts in the pool."""
