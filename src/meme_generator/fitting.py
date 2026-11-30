"""Caption fitting: wrapping, shrinking, and outline width."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from PIL import ImageFont

LINE_WIDTH_RATIO = 0.9
BLOCK_HEIGHT_RATIO = 0.25


class CaptionTooLong(Exception):
    """The caption cannot fit at the minimum font size without cropping."""

    def __init__(self, part: str | None = None) -> None:
        self.part = part
        super().__init__(f"The {part or 'caption'} is too long to fit.")


@dataclass(frozen=True)
class FittedCaption:
    font_size: int
    lines: tuple[str, ...]
    line_height: int
    outline: int


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def minimum_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def max_line_width(image_width: int) -> int:
    return int(LINE_WIDTH_RATIO * image_width)


def max_block_height(image_height: int) -> int:
    return int(BLOCK_HEIGHT_RATIO * image_height)


def normalize_caption(text: str) -> str:
    """Uppercase before wrapping so measuring and drawing see the same glyphs."""
    return " ".join(text.upper().split())


def line_width(line: str, font: ImageFont.FreeTypeFont, outline: int) -> int:
    """Width of a line including the outline on both sides."""
    return math.ceil(font.getlength(line)) + 2 * outline


def line_height(font: ImageFont.FreeTypeFont, outline: int) -> int:
    ascent, descent = font.getmetrics()
    return ascent + descent + 2 * outline


def wrap_caption(text: str, measure: Callable[[str], int], max_width: int) -> tuple[str, ...]:
    """Greedy wrap at word boundaries. A single overlong word stays intact."""
    lines: list[str] = []
    current = ""
    for word in normalize_caption(text).split():
        candidate = f"{current} {word}" if current else word
        if not current or measure(candidate) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return tuple(lines)


def fit_caption(
    text: str,
    image_width: int,
    image_height: int,
    font_for_size: Callable[[int], ImageFont.FreeTypeFont],
) -> FittedCaption:
    """Wrap and shrink one caption until it fits its line and block limits."""
    line_limit = max_line_width(image_width)
    block_limit = max_block_height(image_height)
    for size in range(initial_font_size(image_height), minimum_font_size(image_height) - 1, -1):
        outline = stroke_width(size)
        font = font_for_size(size)
        measure = partial(line_width, font=font, outline=outline)
        lines = wrap_caption(text, measure, line_limit)
        if any(line_width(line, font, outline) > line_limit for line in lines):
            continue
        height = line_height(font, outline)
        if len(lines) * height <= block_limit:
            return FittedCaption(font_size=size, lines=lines, line_height=height, outline=outline)
    raise CaptionTooLong()
