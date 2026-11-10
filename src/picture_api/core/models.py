from typing import Any

from pydantic import AliasChoices, BaseModel, Field, field_validator

from picture_api.core.enums import Rating


class PostQuery(BaseModel):
    tags: list[str] = Field(default_factory=list)
    limit: int | None = None
    rating: Rating | None = None
    page: int = 1
    # Sort, etc.


class Post(BaseModel):
    id: int
    file_url: str
    preview_url: str | None
    score: int = 0
    height: int = Field(validation_alias=AliasChoices("height", "image_height"))
    width: int = Field(validation_alias=AliasChoices("width", "image_width"))
    rating: Rating
    tags: list[str]

    @field_validator("score", mode="before")
    @classmethod
    def _validate_score(cls, raw_score: Any):
        if raw_score is None:
            return 0
        return raw_score

    @field_validator("tags", mode="before")
    @classmethod
    def _validate_tags(cls, raw_tags: Any) -> list[str]:
        if isinstance(raw_tags, list):
            return [str(tag) for tag in raw_tags]
        if isinstance(raw_tags, str):
            return raw_tags.strip().split()
        return []

    @field_validator("rating", mode="before")
    @classmethod
    def _validate_rating(cls, raw_rating: str) -> Rating:
        if not isinstance(raw_rating, str):
            return Rating.GENERAL

        match raw_rating.lower():
            case "g" | "general":
                return Rating.GENERAL
            case "s" | "safe" | "sensitive":
                return Rating.SENSITIVE
            case "q" | "questionable":
                return Rating.QUESTIONABLE
            case "e" | "explicit":
                return Rating.EXPLICIT
            case _:
                return Rating.GENERAL


class CommentQuery(BaseModel):
    post_id: int | None = None


class Comment(BaseModel):
    id: int
    post_id: int
    body: str
    creator: str
    creator_id: int


class TagQuery(BaseModel):
    id: int | None = None
    limit: int | None = None


class Tag(BaseModel):
    type: int  # TODO: use enum for this
    count: int
    name: str
    ambiguous: bool = False
    id: int
