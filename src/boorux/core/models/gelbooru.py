from datetime import datetime

from pydantic import AliasChoices, Field

from boorux.core.models.base import Comment, Post, Tag


class GelbooruPost(Post):
    """Represent a post on Gelbooru-based imageboards."""

    directory: int | str
    """Directory identifier on the image server."""

    image: str
    """Media filename on the server."""

    status: str
    """Publication status of the post (e.g., `'active'`)."""

    updated_at: datetime = Field(validation_alias=AliasChoices("updated_at", "change"))
    """Timestamp when the post was last modified."""

    uploader_name: str = Field(validation_alias=AliasChoices("uploader_name", "owner"))
    """Username of the uploader."""

    sample: bool = False
    """Whether a resized sample image exists."""

    sample_width: int = 0
    """Width of the sample image in pixels."""

    sample_height: int = 0
    """Height of the sample image in pixels."""

    has_notes: bool = False
    """Whether image notes exist on this post."""

    comment_count: int = 0
    """Total number of user comments on this post."""


class GelbooruTag(Tag):
    """Represent a tag on a Gelbooru-based imageboard."""

    ambiguous: bool = False
    """Whether the tag is ambiguous and requires disambiguation."""


class GelbooruComment(Comment):
    """Represent a user comment on a Gelbooru post."""

    creator_name: str = Field(validation_alias=AliasChoices("creator_name", "creator"))
    """Username of the comment author."""
