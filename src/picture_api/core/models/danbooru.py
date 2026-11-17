from datetime import datetime
from typing import Any

from pydantic import AliasChoices, BaseModel, Field, field_validator

from picture_api.core.enums import Rating
from picture_api.core.models.base import Comment, Pool, Post, Tag, TagList


class DanbooruMediaVariant(BaseModel):
    type: str
    url: str
    width: int
    height: int
    file_ext: str


class DanbooruMediaAsset(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime
    md5: str | None = None
    file_ext: str
    file_size: int
    image_width: int
    image_height: int
    duration: float | None = None
    status: str
    file_key: str | None = None
    is_public: bool
    pixel_hash: str | None = None
    variants: list[DanbooruMediaVariant] = Field(default_factory=list)


class DanbooruPost(Post):
    created_at: datetime
    updated_at: datetime
    uploader_id: int | None = Field(
        default=None, validation_alias=AliasChoices("uploader_id", "creator_id")
    )
    # TODO: make uploader_name field. It will grab id from additional field uploader (user type)
    approver_id: int | None = None
    pixiv_id: int | None = None

    file_ext: str
    file_size: int
    fav_count: int
    up_score: int
    down_score: int

    tags_general: TagList = Field(
        default_factory=list, validation_alias="tag_string_general"
    )
    tags_artist: TagList = Field(
        default_factory=list, validation_alias="tag_string_artist"
    )
    tags_copyright: TagList = Field(
        default_factory=list, validation_alias="tag_string_copyright"
    )
    tags_character: TagList = Field(
        default_factory=list, validation_alias="tag_string_character"
    )
    tags_meta: TagList = Field(default_factory=list, validation_alias="tag_string_meta")

    tag_count: int
    tag_count_general: int
    tag_count_artist: int
    tag_count_character: int
    tag_count_copyright: int
    tag_count_meta: int

    has_children: bool
    has_active_children: bool
    has_visible_children: bool
    has_large: bool

    is_pending: bool
    is_flagged: bool
    is_deleted: bool
    is_banned: bool
    bit_flags: int

    last_comment_bumped_at: datetime | None = None
    last_noted_at: datetime | None = None
    last_commented_at: datetime | None = None

    media_asset: DanbooruMediaAsset | None = None

    @field_validator("rating", mode="before")
    @classmethod
    def _validate_rating(cls, raw_rating: Any) -> Rating:
        # 's' stands for Sensitive, not 'safe' here
        if isinstance(raw_rating, str) and raw_rating.lower() == "s":
            return Rating.SENSITIVE
        return super()._validate_rating(raw_rating)


class DanbooruComment(Comment):
    score: int

    is_deleted: bool
    is_sticky: bool
    do_not_bump_post: bool

    updater_id: int

    updated_at: datetime


class DanbooruTag(Tag):
    created_at: datetime
    updated_at: datetime
    is_deprecated: bool
    words: list[str] = Field(default_factory=list)


class DanbooruPool(Pool):
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_deleted: bool

    post_ids: list[int] = Field(default_factory=list)
