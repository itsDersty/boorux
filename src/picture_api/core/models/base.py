from typing import Annotated, Any

from pydantic import AliasChoices, BaseModel, BeforeValidator, Field, field_validator

from picture_api.core.enums import Rating, TagCategory


def _split_tags(raw_tags: Any) -> list[str]:
    if isinstance(raw_tags, list):
        return [str(tag) for tag in raw_tags]
    if isinstance(raw_tags, str):
        return raw_tags.strip().split()
    return []


TagList = Annotated[list[str], BeforeValidator(_split_tags)]


class Post(BaseModel):
    id: int
    file_url: str | None = None
    preview_url: str | None = Field(
        default=None, validation_alias=AliasChoices("preview_url", "preview_file_url")
    )
    sample_url: str | None = Field(
        default=None, validation_alias=AliasChoices("sample_url", "large_file_url")
    )
    score: int = 0
    height: int = Field(validation_alias=AliasChoices("height", "image_height"))
    width: int = Field(validation_alias=AliasChoices("width", "image_width"))
    rating: Rating
    tags: TagList = Field(
        validation_alias=AliasChoices("tags", "tag_string"), default_factory=list
    )
    hash: str | None = Field(default=None, validation_alias=AliasChoices("hash", "md5"))
    source: str | None = None
    parent_id: int | None = None

    @field_validator("score", mode="before")
    @classmethod
    def _validate_score(cls, raw_score: Any):
        if raw_score is None:
            return 0
        return raw_score

    @field_validator("rating", mode="before")
    @classmethod
    def _validate_rating(cls, raw_rating: Any) -> Rating:
        if not isinstance(raw_rating, str):
            return Rating.GENERAL

        match raw_rating.lower():  # TODO: maybe move this to Rating's enum _missing_?
            case "g" | "general" | "s" | "safe":
                return Rating.GENERAL
            case "sensitive":
                return Rating.SENSITIVE
            case "q" | "questionable":
                return Rating.QUESTIONABLE
            case "e" | "explicit":
                return Rating.EXPLICIT
            case _:
                return Rating.GENERAL

    @field_validator("parent_id", mode="before")
    @classmethod
    def _validate_parent_id(cls, parent_id: Any):
        if parent_id in (0, "0", ""):
            return
        return parent_id


class Comment(BaseModel):
    id: int
    post_id: int
    body: str
    creator: str | None = None
    creator_id: int


class Tag(BaseModel):
    category: TagCategory = Field(validation_alias=AliasChoices("category", "type"))
    # TODO: use enum for categories
    post_count: int = Field(validation_alias=AliasChoices("post_count", "count"))
    name: str
    id: int


class Pool(BaseModel):
    id: int
    name: str
    description: str


class PoolDetail(Pool): ...  # TODO: moebooru using it, i will move it
