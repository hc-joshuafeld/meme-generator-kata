"""Rules for one Caption text: normalize it, then reject what the Meme cannot show."""

import re
import unicodedata
from functools import cache

from fontTools.ttLib import TTFont  # pyright: ignore[reportMissingTypeStubs]

from meme_generator.fitting import FONT_PATH
from meme_generator.limits import MAX_TEXT_CHARS

_SPACES = re.compile(r"[^\S\n]+")


class CaptionRejected(ValueError):
    """A Caption text breaks a rule. Carries the HTTP status and the error code."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


@cache
def _font_code_points() -> frozenset[int]:
    with TTFont(FONT_PATH, lazy=True) as anton:
        cmap = anton.getBestCmap()
    if cmap is None:
        raise RuntimeError(f"{FONT_PATH.name} has no Unicode character map")
    return frozenset(cmap)


def _drawable(char: str) -> bool:
    """The font has a glyph for the character and for its uppercase form, which is drawn."""
    code_points = _font_code_points()
    return all(ord(c) in code_points for c in char + char.upper())


def _readable(char: str) -> str:
    """The character itself, or U+XXXX if it is invisible on its own (format, mark, space)."""
    if unicodedata.category(char)[0] in "CMZ":
        return f"U+{ord(char):04X}"
    return char


def prepare_caption(text: str, part: str) -> str:
    """Return `text` normalized, or raise CaptionRejected for the first rule it breaks.

    Line endings become `\\n`. Rules in order: control characters other than `\\n`, then
    at most MAX_TEXT_CHARS characters (counted after trimming, before uppercasing), then
    characters the font cannot draw. `part` names the text in messages, e.g. "top text".
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if any(c != "\n" and unicodedata.category(c) == "Cc" for c in text):
        raise CaptionRejected(
            400,
            "control_characters",
            f"The {part} contains control characters. Only line breaks are allowed.",
        )

    lines = (_SPACES.sub(" ", line).strip() for line in text.split("\n"))
    text = "\n".join(line for line in lines if line)
    if len(text) > MAX_TEXT_CHARS:
        raise CaptionRejected(
            400,
            "too_many_characters",
            f"The {part} has {len(text)} characters. At most {MAX_TEXT_CHARS} are allowed.",
        )

    missing = dict.fromkeys(c for c in text if c != "\n" and not _drawable(c))
    if missing:
        names = " ".join(map(_readable, missing))
        raise CaptionRejected(
            422,
            "unsupported_characters",
            f"The {part} contains characters the font cannot draw: {names}",
        )
    return text
