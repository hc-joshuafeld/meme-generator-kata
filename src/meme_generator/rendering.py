"""Rendering: draw the Caption on one frame."""

from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import (
    CaptionTooLong,
    FittedCaption,
    fit_caption,
    initial_font_size,
)

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def _fit(text: str, part: str, width: int, height: int) -> FittedCaption:
    try:
        return fit_caption(text, width, height, _font)
    except CaptionTooLong as exc:
        raise CaptionTooLong(part) from exc


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Top and bottom are fitted independently. A caption that cannot fit at the
    minimum size raises CaptionTooLong instead of losing words.
    """
    meme = frame.copy()
    width, height = meme.size
    draw = ImageDraw.Draw(meme)

    def write(fit: FittedCaption, block_top: int) -> None:
        font = _font(fit.font_size)
        for index, line in enumerate(fit.lines):
            draw.text(
                (width / 2, block_top + index * fit.line_height),
                line,
                anchor="ma",
                font=font,
                fill=FILL,
                stroke_width=fit.outline,
                stroke_fill=OUTLINE,
            )

    if top_text:
        top_fit = _fit(top_text, "top", width, height)
        write(top_fit, height // 10)
    if bottom_text:
        bottom_fit = _fit(bottom_text, "bottom", width, height)
        block_bottom = height - height // 10
        write(bottom_fit, block_bottom - len(bottom_fit.lines) * bottom_fit.line_height)
    return meme
