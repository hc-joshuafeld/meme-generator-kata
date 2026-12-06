from PIL import Image, ImageChops

from meme_generator.rendering import render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


TEXT_150 = (
    "When the code finally compiles after three hours of debugging and you realize "
    "you forgot to save the file before running all the tests again right now"
)


def changed_columns(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[0], bbox[2]


def test_long_caption_stays_inside_image() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    left, right = changed_columns(source, render_caption(source, TEXT_150, None))
    # Lines are at most 90 % of the width, centred: 20 px free on each side, minus the outline.
    assert left >= 15
    assert right <= 385


def test_150_chars_on_400x400_stay_in_top_quarter() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, TEXT_150, None))
    margin = 400 // 40
    assert top < margin + 400 // 10
    assert bottom <= margin + 400 // 4 + 2


def test_150_chars_on_400x400_bottom_stay_in_bottom_quarter() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, TEXT_150))
    margin = 400 // 40
    assert top >= 400 - margin - 400 // 4 - 2
    assert bottom > 400 - margin - 400 // 10


def test_long_top_text_does_not_change_bottom_text() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    lower_half = (0, 200, 400, 400)
    short_top = render_caption(source, "hi", "bottom").crop(lower_half)
    long_top = render_caption(source, TEXT_150, "bottom").crop(lower_half)
    assert ImageChops.difference(short_top, long_top).getbbox() is None
