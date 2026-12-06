"""Caption fitting: break at line breaks and word boundaries, shrink the font until it fits."""

from dataclasses import dataclass
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
LINE_SPACING = 4
MIN_FONT_PX = 14
LINE_WIDTH_SHARE = 0.9
BLOCK_HEIGHT_SHARE = 0.25

_MEASURE = ImageDraw.Draw(Image.new("L", (1, 1)))


class CaptionTooLong(ValueError):
    """The text does not fit even at the minimum font size."""

    def __init__(self, part: str = "text") -> None:
        super().__init__(f"The {part} does not fit on the image. Shorten it or use a larger image.")
        self.part = part


@dataclass(frozen=True)
class FittedCaption:
    size: int
    lines: list[str]


@cache
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def initial_font_size(image_height: int) -> int:
    return max(MIN_FONT_PX, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(MIN_FONT_PX, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def _block_height(lines: list[str], size: int) -> int:
    left_top_right_bottom = _MEASURE.multiline_textbbox(
        (0, 0),
        "\n".join(lines),
        font=font(size),
        spacing=LINE_SPACING,
        align="center",
        stroke_width=stroke_width(size),
    )
    return int(left_top_right_bottom[3] - left_top_right_bottom[1])


def _wrap(paragraphs: list[list[str]], size: int, max_width: float) -> list[str] | None:
    """Greedy word wrap, each paragraph on new lines. None if a word is wider than a line."""
    measure = font(size).getlength
    lines: list[str] = []
    for words in paragraphs:
        paragraph: list[str] = []
        for word in words:
            if measure(word) > max_width:
                return None
            candidate = f"{paragraph[-1]} {word}" if paragraph else word
            if paragraph and measure(candidate) <= max_width:
                paragraph[-1] = candidate
            else:
                paragraph.append(word)
        lines += paragraph
    return lines


def fit_caption(text: str, width: int, height: int) -> FittedCaption:
    """Largest font size from about 1/10 of the height down to about 1/30 at which the text,
    wrapped to 90 % of the width, is at most a quarter of the height high.

    Each `\\n` starts a new line; empty lines are dropped."""
    paragraphs = [words for line in text.upper().split("\n") if (words := line.split())]
    max_width = LINE_WIDTH_SHARE * width
    max_height = BLOCK_HEIGHT_SHARE * height
    for size in range(initial_font_size(height), min_font_size(height) - 1, -1):
        lines = _wrap(paragraphs, size, max_width)
        if lines is not None and _block_height(lines, size) <= max_height:
            return FittedCaption(size, lines)
    raise CaptionTooLong
