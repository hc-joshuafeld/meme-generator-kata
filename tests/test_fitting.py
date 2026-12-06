"""F3: fitting a Caption text into the image, independent of drawing."""

import pytest
from PIL import ImageFont

from meme_generator.fitting import CaptionTooLong, fit_caption
from meme_generator.rendering import FONT_PATH

TEXT_150 = (
    "When the code finally compiles after three hours of debugging and you realize "
    "you forgot to save the file before running all the tests again right now"
)
WORD_60 = "A" * 60


def line_width(line: str, size: int) -> float:
    return ImageFont.truetype(FONT_PATH, size).getlength(line)


def test_text_150_has_150_chars() -> None:
    assert len(TEXT_150) == 150


def test_short_text_keeps_start_size() -> None:
    fit = fit_caption("hello", 400, 400)
    assert fit.size == 40
    assert fit.lines == ["HELLO"]


def test_long_text_wraps_at_word_boundaries_within_line_width() -> None:
    fit = fit_caption(TEXT_150, 400, 400)
    assert len(fit.lines) > 1
    assert " ".join(fit.lines) == TEXT_150.upper()
    for line in fit.lines:
        assert line_width(line, fit.size) <= 0.9 * 400


def test_repeated_whitespace_collapses() -> None:
    assert fit_caption("  hello   world ", 400, 400).lines == ["HELLO WORLD"]


def test_150_chars_on_400x400_fits() -> None:
    fit = fit_caption(TEXT_150, 400, 400)
    assert 14 <= fit.size < 40


def test_font_never_below_minimum() -> None:
    # On 400 x 900 the minimum is height // 30 = 30 px. At 30 px the 150 characters need
    # six lines, more than a quarter of the height; at about 25 px they would fit.
    with pytest.raises(CaptionTooLong):
        fit_caption(TEXT_150, 400, 900)


def test_text_too_long_at_minimum_raises() -> None:
    with pytest.raises(CaptionTooLong):
        fit_caption(" ".join([TEXT_150] * 3), 400, 400)


def test_minimum_is_at_least_14_px() -> None:
    # height // 30 would be 6; 14 px is the floor, so this text does not fit.
    with pytest.raises(CaptionTooLong):
        fit_caption(TEXT_150, 200, 200)


def test_60_char_word_on_400x400_is_too_long() -> None:
    with pytest.raises(CaptionTooLong):
        fit_caption(WORD_60, 400, 400)


def test_60_char_word_on_800x600_fits_unbroken() -> None:
    fit = fit_caption(WORD_60, 800, 600)
    assert fit.lines == [WORD_60]
    assert 20 <= fit.size < 60
    assert line_width(WORD_60, fit.size) <= 0.9 * 800


def test_line_break_forces_new_line() -> None:
    # "HELLO WORLD" fits on one line at 40 px; the line break still splits it.
    assert fit_caption("hello world", 400, 400).lines == ["HELLO WORLD"]
    assert fit_caption("hello\nworld", 400, 400).lines == ["HELLO", "WORLD"]


def test_long_lines_still_wrap_after_line_break() -> None:
    fit = fit_caption(f"top\n{TEXT_150}", 400, 400)
    assert fit.lines[0] == "TOP"
    assert " ".join(fit.lines[1:]) == TEXT_150.upper()


def test_empty_lines_are_dropped() -> None:
    assert fit_caption("hello\n\n   \nworld\n", 400, 400).lines == ["HELLO", "WORLD"]
