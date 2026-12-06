"""Rendering: draw the Caption on one frame."""

from PIL import Image, ImageDraw

from meme_generator.captions import prepare_caption
from meme_generator.fitting import (
    FONT_PATH,
    LINE_SPACING,
    CaptionTooLong,
    FittedCaption,
    fit_caption,
    font,
    initial_font_size,
    stroke_width,
)

__all__ = ["FONT_PATH", "load_font", "render_caption"]

FILL = "white"
OUTLINE = "black"


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    font(initial_font_size(1000))


def _fit(text: str, part: str, width: int, height: int) -> FittedCaption | None:
    """None if nothing is left of the text after normalizing."""
    text = prepare_caption(text, part)
    if not text:
        return None
    try:
        return fit_caption(text, width, height)
    except CaptionTooLong:
        raise CaptionTooLong(part) from None


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Top text and Bottom text are checked and fitted independently, Top text first. Raises
    CaptionRejected for the first rule a part breaks, or CaptionTooLong if it does not fit,
    before anything is drawn.
    """
    width, height = frame.size
    top = _fit(top_text, "top text", width, height) if top_text else None
    bottom = _fit(bottom_text, "bottom text", width, height) if bottom_text else None

    meme = frame.copy()
    draw = ImageDraw.Draw(meme)
    margin = max(4, height // 40)

    def write(xy: tuple[float, float], caption: FittedCaption, anchor: str) -> None:
        draw.multiline_text(
            xy,
            "\n".join(caption.lines),
            anchor=anchor,
            font=font(caption.size),
            fill=FILL,
            spacing=LINE_SPACING,
            align="center",
            stroke_width=stroke_width(caption.size),
            stroke_fill=OUTLINE,
        )

    if top:
        write((width / 2, margin), top, "ma")
    if bottom:
        write((width / 2, height - margin), bottom, "md")
    return meme
