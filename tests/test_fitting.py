import math
from functools import cache

import pytest
from PIL import ImageFont

from meme_generator.fitting import (
    CaptionTooLong,
    fit_caption,
    initial_font_size,
    line_width,
    max_block_height,
    max_line_width,
    minimum_font_size,
    normalize_caption,
    wrap_caption,
)
from meme_generator.rendering import FONT_PATH

CAPTION_150 = ("the quick brown fox jumps over the lazy dog " * 4)[:150]
OVERLONG_WORD = "W" * 60


@cache
def font_for_size(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def test_initial_font_size_is_a_tenth_of_the_height() -> None:
    assert initial_font_size(400) == 40
    assert initial_font_size(80) == 14


def test_minimum_font_size_is_a_thirtieth_but_at_least_14() -> None:
    assert minimum_font_size(400) == 14
    assert minimum_font_size(900) == 30


def test_max_line_width_is_90_percent() -> None:
    assert max_line_width(400) == 360


def test_max_block_height_is_a_quarter() -> None:
    assert max_block_height(400) == 100


def test_normalize_caption_uppercases_and_collapses_whitespace() -> None:
    assert normalize_caption("  hello \n\t world  ") == "HELLO WORLD"


def test_line_width_includes_the_stroke() -> None:
    font = font_for_size(40)
    without_stroke = math.ceil(font.getlength("HELLO"))
    assert line_width("HELLO", font, 0) == without_stroke
    assert line_width("HELLO", font, 3) == without_stroke + 6


def test_wrap_caption_breaks_at_word_boundaries_without_losing_words() -> None:
    lines = wrap_caption("one two three four five six", len, 12)

    assert " ".join(lines) == "ONE TWO THREE FOUR FIVE SIX"
    assert len(lines) > 1
    assert all(len(line) <= 12 for line in lines)


def test_wrap_caption_keeps_a_single_overlong_word_intact() -> None:
    assert wrap_caption("x" * 20, len, 10) == ("X" * 20,)


def test_fit_caption_fits_150_characters_on_a_400_square() -> None:
    fitted = fit_caption(CAPTION_150, 400, 400, font_for_size)

    assert len(CAPTION_150) == 150
    assert len(fitted.lines) * fitted.line_height <= max_block_height(400)
    assert " ".join(fitted.lines) == normalize_caption(CAPTION_150)
    assert fitted.font_size < initial_font_size(400)
    assert minimum_font_size(400) <= fitted.font_size
    font = font_for_size(fitted.font_size)
    assert all(
        line_width(line, font, fitted.outline) <= max_line_width(400) for line in fitted.lines
    )


def test_fit_caption_raises_for_a_single_word_wider_than_the_line() -> None:
    with pytest.raises(CaptionTooLong):
        fit_caption(OVERLONG_WORD, 400, 400, font_for_size)


def test_a_single_overlong_word_shrinks_instead_of_failing() -> None:
    fitted = fit_caption("W" * 30, 400, 400, font_for_size)

    assert fitted.lines == ("W" * 30,)
    assert fitted.font_size < initial_font_size(400)
    assert minimum_font_size(400) <= fitted.font_size
    font = font_for_size(fitted.font_size)
    assert line_width(fitted.lines[0], font, fitted.outline) <= max_line_width(400)


def test_fit_caption_starts_at_the_initial_size_when_the_caption_fits() -> None:
    fitted = fit_caption("hi", 400, 400, font_for_size)

    assert fitted.font_size == initial_font_size(400)


def test_top_and_bottom_are_fitted_independently() -> None:
    top = fit_caption("hi", 400, 400, font_for_size)
    bottom = fit_caption(CAPTION_150, 400, 400, font_for_size)

    assert top.font_size == initial_font_size(400)
    assert bottom.font_size < initial_font_size(400)
