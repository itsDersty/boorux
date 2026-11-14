from enum import StrEnum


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
