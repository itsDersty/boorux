from enum import StrEnum


class Rating(StrEnum):
    GENERAL = "general"
    """Safe for work content."""

    SENSITIVE = "sensitive"
    """Todo:AddDocstringHere!"""

    QUESTIONABLE = "questionable"
    """Todo:AddDocstringHere!"""

    EXPLICIT = "explicit"
    """Not safe for work content."""
