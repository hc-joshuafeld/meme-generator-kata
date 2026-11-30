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
    image_path = tmp_path / "square.jpg"
    Image.new("RGB", (400, 400), "teal").save(image_path, format="JPEG")

    page.goto("/")
    page.get_by_label("Image").set_input_files(image_path)
    page.get_by_label("Top text").fill("W" * 60)
    page.get_by_role("button", name="Create meme").click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("too long")
    expect(alert).to_contain_text("top")
