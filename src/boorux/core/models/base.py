from datetime import datetime
from typing import Annotated, Any

from pydantic import AliasChoices, BaseModel, BeforeValidator, Field, field_validator

from boorux.core.enums import Rating, TagCategory


def _split_tags(raw_tags: Any) -> list[str]:
    if isinstance(raw_tags, list):
        return [str(tag) for tag in raw_tags]
    if isinstance(raw_tags, str):
        return raw_tags.strip().split()
    return []


TagList = Annotated[list[str], BeforeValidator(_split_tags)]


class Post(BaseModel):
    """Represent an imageboard post across all booru engines."""

    id: int
    """Unique numeric identifier of the post."""

    file_url: str | None = None
    """Direct URL to the original full-resolution media file, if available."""

    preview_url: str | None = Field(
        default=None, validation_alias=AliasChoices("preview_url", "preview_file_url")
    )
    """Direct URL to the thumbnail or preview image."""

    sample_url: str | None = Field(
        default=None, validation_alias=AliasChoices("sample_url", "large_file_url")
    )
    """Direct URL to a resized sample or display image."""

    score: int = 0
    """Net score of the post (upvotes minus downvotes)."""

    height: int = Field(validation_alias=AliasChoices("height", "image_height"))
    """Height of the media file in pixels."""

    width: int = Field(validation_alias=AliasChoices("width", "image_width"))
    """Width of the media file in pixels."""

    rating: Rating
    """Content safety rating of the post."""

    tags: TagList = Field(
        validation_alias=AliasChoices("tags", "tag_string"), default_factory=list
    )
    """List of tags associated with the post."""

    md5: str | None = Field(default=None, validation_alias=AliasChoices("md5", "hash"))
    # can be moved to engines? Maybe some booru engines doesn't support md5? Anyway i will keep it here for now
    """MD5 hash of the original media file."""

    source: str | None = None
    """Origin or source URL of the media, if provided."""

    parent_id: int | None = None
    """ID of the parent post if this post belongs to a relationship group."""

    @field_validator("score", mode="before")
    @classmethod
    def _validate_score(cls, raw_score: Any) -> Any:
        if raw_score in {None, ""}:
            return 0
        return raw_score

    @field_validator("source", mode="before")
    @classmethod
    def _validate_source(cls, source: Any) -> Any:
        if isinstance(source, str) and not source:
            return None
        return source

    @field_validator("parent_id", mode="before")
    @classmethod
    def _validate_parent_id(cls, parent_id: Any) -> Any:
        if parent_id in {0, "0", ""}:
            return None
        return parent_id


class Comment(BaseModel):
    """Represent a user comment on a post."""

    id: int
    """Unique numeric identifier of the comment."""

    post_id: int
    """ID of the post this comment belongs to."""

    body: str
    """Text content of the comment."""

    creator_id: int
    """ID of the user who posted the comment."""

    created_at: datetime
    """Timestamp when the comment was created."""


class Tag(BaseModel):
    """Represent a tag across all booru engines."""

    category: TagCategory = Field(validation_alias=AliasChoices("category", "type"))
    """Category classification of the tag."""

    post_count: int = Field(validation_alias=AliasChoices("post_count", "count"))
    """Number of posts currently tagged with this tag."""

    name: str
    """Name of the tag."""

    id: int
    """Unique numeric identifier of the tag."""


class Pool(BaseModel):
    """Represent a group or collection of related posts."""

    created_at: datetime
    """Timestamp when the pool was created."""

    updated_at: datetime
    """Timestamp when the pool was last updated."""

    id: int
    """Unique numeric identifier of the pool."""

    name: str
    """Name or title of the pool."""

    description: str
    """Text description of the pool."""
