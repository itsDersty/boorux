from enum import IntEnum, StrEnum


class Rating(StrEnum):
    """Content rating classifications."""

    GENERAL = "general"
    """Safe for work (SFW) content without nudity, sexual themes, or graphic violence."""

    SENSITIVE = "sensitive"
    """Mildly suggestive content, such as swimsuits, revealing outfits, or non-explicit nudity."""

    QUESTIONABLE = "questionable"
    """Borderline NSFW content featuring strong sexual themes, partial nudity, or provocative poses."""

    EXPLICIT = "explicit"
    """Not safe for work (NSFW) content containing explicit sexual acts, genitalia, or graphic violence."""

    @classmethod
    def _missing_(cls, value: object) -> "Rating | None":
        if not isinstance(value, str):
            return None

        match value.lower():
            case "g" | "general" | "s" | "safe":
                return cls.GENERAL
            case "sensitive":
                return cls.SENSITIVE
            case "q" | "questionable":
                return cls.QUESTIONABLE
            case "e" | "explicit":
                return cls.EXPLICIT
            case _:
                return cls.GENERAL


class TagCategory(IntEnum):
    """Tag categories."""

    # TODO: this enum is eligible for Danbooru and Moebooru engines, i'm not sure about Gelbooru-based sites.

    GENERAL = 0
    """General tags describing objects, actions, clothing, or attributes."""

    ARTIST = 1
    """Names or aliases of the creator, illustrator, or circle."""

    COPYRIGHT = 3
    """Source material, franchise, series, or intellectual property."""

    CHARACTER = 4
    """Names of specific characters appearing in the image."""

    META = 5
    """Technical metadata, image format, resolution, or commentary tags."""

    # TODO: Add 6 enum?
