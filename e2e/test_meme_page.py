"""The meme page in a real browser (pytest-playwright)."""

from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, expect


def test_jpeg_with_top_text_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("hello")
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)


def test_too_long_caption_shows_error(page: Page, tmp_path: Path) -> None:
    square = tmp_path / "square-400.jpg"
    Image.new("RGB", (400, 400), (60, 120, 160)).save(square, format="JPEG")
    page.goto("/")
    page.get_by_label("Image").set_input_files(square)
    page.get_by_label("Top text").fill("A" * 60)
    page.get_by_role("button", name="Create meme").click()

    expect(page.get_by_role("alert")).to_have_text(
        "Error 422: The top text does not fit on the image. Shorten it or use a larger image."
    )
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_enter_inserts_line_break(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    top_text = page.get_by_label("Top text")
    expect(top_text).to_have_js_property("tagName", "TEXTAREA")
    top_text.press_sequentially("hello")
    top_text.press("Enter")
    top_text.press_sequentially("world")

    expect(top_text).to_have_value("hello\nworld")
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()

    page.get_by_role("button", name="Create meme").click()
    expect(page.get_by_role("img", name="Meme")).to_be_visible()


def test_bottom_text_is_a_textarea(page: Page) -> None:
    page.goto("/")
    expect(page.get_by_label("Bottom text")).to_have_js_property("tagName", "TEXTAREA")


def create_meme(page: Page, jpeg_path: Path, top_text: str) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill(top_text)
    page.get_by_role("button", name="Create meme").click()


def test_unsupported_characters_shows_error(page: Page, jpeg_path: Path) -> None:
    create_meme(page, jpeg_path, "hi 😀 ✓")
    expect(page.get_by_role("alert")).to_have_text(
        "Error 422: The top text contains characters the font cannot draw: 😀 ✓"
    )
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_too_many_characters_shows_error(page: Page, jpeg_path: Path) -> None:
    create_meme(page, jpeg_path, "A" * 201)
    expect(page.get_by_role("alert")).to_have_text(
        "Error 400: The top text has 201 characters. At most 200 are allowed."
    )
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_control_characters_shows_error(page: Page, jpeg_path: Path) -> None:
    create_meme(page, jpeg_path, "hello\tworld")
    expect(page.get_by_role("alert")).to_have_text(
        "Error 400: The top text contains control characters. Only line breaks are allowed."
    )
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()
