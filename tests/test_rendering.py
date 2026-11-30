import pytest
from PIL import Image, ImageChops

from meme_generator.fitting import CaptionTooLong
from meme_generator.rendering import render_caption

CAPTION_150 = ("the quick brown fox jumps over the lazy dog " * 4)[:150]
OVERLONG_WORD = "W" * 60


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))

    assert top >= source.height // 10 - 2
    assert bottom <= source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))

    assert top >= source.height * 3 // 4 - 10
    assert bottom <= source.height * 9 // 10 + 2


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


def test_long_caption_wraps_and_stays_inside_the_top_block() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    meme = render_caption(source, CAPTION_150, None)
    top, bottom = changed_rows(source, meme)

    assert top >= source.height // 10 - 2
    assert bottom <= source.height // 10 + source.height // 4 + 5


def test_top_and_bottom_stay_in_separate_bands() -> None:
    source = Image.new("RGB", (400, 400), "black")
    meme = render_caption(source, "hi", CAPTION_150)
    diff = ImageChops.difference(source, meme)
    bbox = diff.getbbox()
    assert bbox is not None

    assert diff.crop((0, 0, source.width, source.height // 2)).getbbox() is not None
    assert diff.crop((0, source.height // 2, source.width, source.height)).getbbox() is not None
    assert bbox[1] >= source.height // 10 - 2
    assert bbox[3] <= source.height * 9 // 10 + 2
    middle_top = source.height // 10 + source.height // 4 + 1
    middle_bottom = source.height * 9 // 10 - source.height // 4 - 1
    assert diff.crop((0, middle_top, source.width, middle_bottom)).getbbox() is None


def test_single_words_are_never_cropped() -> None:
    source = Image.new("RGB", (400, 400), "black")

    with pytest.raises(CaptionTooLong) as top_error:
        render_caption(source, OVERLONG_WORD, None)
    assert top_error.value.part == "top"

    with pytest.raises(CaptionTooLong) as bottom_error:
        render_caption(source, None, OVERLONG_WORD)
    assert bottom_error.value.part == "bottom"


def test_caption_is_uppercased_and_whitespace_normalized() -> None:
    source = Image.new("RGB", (400, 300), "black")
    loose = render_caption(source, "  hello \n\t world ", None)
    normalized = render_caption(source, "HELLO WORLD", None)

    assert ImageChops.difference(loose, normalized).getbbox() is None
