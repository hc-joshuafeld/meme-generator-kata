import io
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from meme_generator.app import create_app


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with TestClient(create_app()) as test_client:
        yield test_client


def jpeg_bytes() -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (200, 100), "teal").save(out, format="JPEG")
    return out.getvalue()


def test_health(client: httpx.Client) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_root_serves_the_meme_page(client: httpx.Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "/memes" in response.text


def test_meme_without_caption_is_400(client: httpx.Client) -> None:
    response = client.post("/memes", files={"image": ("a.jpg", jpeg_bytes())})
    assert response.status_code == 400
    assert response.json()["error"] == "caption_missing"


@pytest.fixture
def docs_off_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[httpx.Client]:
    monkeypatch.setenv("MEME_DOCS_ENABLED", "false")
    with TestClient(create_app()) as test_client:
        yield test_client


def test_docs_can_be_disabled(docs_off_client: httpx.Client) -> None:
    assert docs_off_client.get("/docs").status_code == 404
    assert docs_off_client.get("/openapi.json").status_code == 404


def square_jpeg_bytes(side: int) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (side, side), "teal").save(out, format="JPEG")
    return out.getvalue()


TOO_LONG = "A" * 60


@pytest.mark.parametrize(
    ("data", "part"),
    [
        ({"top_text": TOO_LONG}, "top text"),
        ({"bottom_text": TOO_LONG}, "bottom text"),
        ({"top_text": "hello", "bottom_text": TOO_LONG}, "bottom text"),
        ({"top_text": TOO_LONG, "bottom_text": TOO_LONG}, "top text"),
    ],
)
def test_caption_too_long_is_422(client: httpx.Client, data: dict[str, str], part: str) -> None:
    response = client.post("/memes", files={"image": ("a.jpg", square_jpeg_bytes(400))}, data=data)
    assert response.status_code == 422
    assert response.json() == {
        "error": "caption_too_long",
        "message": f"The {part} does not fit on the image. Shorten it or use a larger image.",
    }


# F1: rules for Caption texts. A large image, so that 200 characters fit.
BIG = square_jpeg_bytes(2000)
TEXT_200 = " ".join(["ABCD"] * 40) + "E"
TEXT_201 = TEXT_200 + "F"


def post_texts(client: httpx.Client, data: dict[str, str], image: bytes = BIG) -> httpx.Response:
    return client.post("/memes", files={"image": ("a.jpg", image)}, data=data)


def test_text_200_has_200_chars() -> None:
    assert len(TEXT_200) == 200
    assert len(TEXT_201) == 201


@pytest.mark.parametrize(
    ("field", "part"), [("top_text", "top text"), ("bottom_text", "bottom text")]
)
def test_unsupported_characters_is_422(client: httpx.Client, field: str, part: str) -> None:
    response = post_texts(client, {field: "ok 😀 Ж ✓ 中 😀 ✓"})
    assert response.status_code == 422
    assert response.json() == {
        "error": "unsupported_characters",
        "message": f"The {part} contains characters the font cannot draw: 😀 Ж ✓ 中",
    }


def test_invisible_unsupported_characters_are_named_by_code_point(client: httpx.Client) -> None:
    # Right-to-left override and a combining mark Anton lacks would be unreadable as is.
    response = post_texts(client, {"top_text": "ok \u202e x\u20dd 😀"})
    assert response.status_code == 422
    assert response.json()["message"] == (
        "The top text contains characters the font cannot draw: U+202E U+20DD 😀"
    )


def test_supported_special_characters_are_accepted(client: httpx.Client) -> None:
    response = post_texts(client, {"top_text": "ä ö ü ß é € … –", "bottom_text": "Äpfel – 5 €"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


@pytest.mark.parametrize("control", ["\t", "\x00", "\x1b", "\x7f"])
@pytest.mark.parametrize(
    ("field", "part"), [("top_text", "top text"), ("bottom_text", "bottom text")]
)
def test_control_characters_are_400(
    client: httpx.Client, control: str, field: str, part: str
) -> None:
    response = post_texts(client, {field: f"hello{control}world"})
    assert response.status_code == 400
    assert response.json() == {
        "error": "control_characters",
        "message": f"The {part} contains control characters. Only line breaks are allowed.",
    }


@pytest.mark.parametrize("text", ["\thello", "hello\x0b", "\x1fhi", "hi\x85", "\t"])
@pytest.mark.parametrize(
    ("field", "part"), [("top_text", "top text"), ("bottom_text", "bottom text")]
)
def test_control_characters_at_the_ends_are_400(
    client: httpx.Client, text: str, field: str, part: str
) -> None:
    # A control character must be rejected, not trimmed away with the surrounding whitespace.
    other = "bottom_text" if field == "top_text" else "top_text"
    response = post_texts(client, {field: text, other: "ok"})
    assert response.status_code == 400
    assert response.json()["error"] == "control_characters"
    assert response.json()["message"].startswith(f"The {part} ")


@pytest.mark.parametrize("line_break", ["\n", "\r\n", "\r"])
def test_line_breaks_are_accepted(client: httpx.Client, line_break: str) -> None:
    response = post_texts(client, {"top_text": f"hello{line_break}world", "bottom_text": "a\nb"})
    assert response.status_code == 200


@pytest.mark.parametrize(
    ("field", "part"), [("top_text", "top text"), ("bottom_text", "bottom text")]
)
def test_more_than_200_characters_is_400(client: httpx.Client, field: str, part: str) -> None:
    response = post_texts(client, {field: TEXT_201})
    assert response.status_code == 400
    assert response.json() == {
        "error": "too_many_characters",
        "message": f"The {part} has 201 characters. At most 200 are allowed.",
    }


def test_200_characters_are_not_too_many(client: httpx.Client) -> None:
    response = post_texts(client, {"top_text": TEXT_200, "bottom_text": TEXT_200})
    assert response.status_code == 200


def test_length_counts_after_trimming_and_collapsing(client: httpx.Client) -> None:
    # 200 characters once spaces at the ends, runs of spaces and empty lines are removed.
    padded = "   " + TEXT_200.replace(" ", "   ", 5) + "  \n\n   \n"
    assert len(padded) > 201
    assert post_texts(client, {"top_text": padded}).status_code == 200


def test_line_break_counts_as_a_character(client: httpx.Client) -> None:
    response = post_texts(client, {"top_text": TEXT_200[:-1] + "\nE"})
    assert response.status_code == 400
    assert response.json()["message"] == "The top text has 201 characters. At most 200 are allowed."


def test_length_counts_before_uppercasing(client: httpx.Client) -> None:
    # 200 code points; uppercased, every ß becomes SS, 301 characters.
    text = " ".join(["ßß"] + ["ß"] * 99)
    assert len(text) == 200
    assert len(text.upper()) == 301
    assert post_texts(client, {"top_text": text}).status_code == 200


@pytest.mark.parametrize(
    ("data", "image", "status", "error", "part"),
    [
        ({"top_text": TEXT_201 + "\t😀"}, BIG, 400, "control_characters", "top text"),
        ({"top_text": TEXT_201 + "😀"}, BIG, 400, "too_many_characters", "top text"),
        (
            {"top_text": "😀 " + TOO_LONG},
            square_jpeg_bytes(400),
            422,
            "unsupported_characters",
            "top text",
        ),
        ({"top_text": "😀", "bottom_text": "a\tb"}, BIG, 422, "unsupported_characters", "top text"),
        (
            {"top_text": "hello", "bottom_text": TEXT_201},
            BIG,
            400,
            "too_many_characters",
            "bottom text",
        ),
        ({"top_text": "a\tb"}, b"not an image", 415, "unsupported_image", None),
    ],
)
def test_first_error_wins(
    client: httpx.Client,
    data: dict[str, str],
    image: bytes,
    status: int,
    error: str,
    part: str | None,
) -> None:
    response = post_texts(client, data, image)
    assert response.status_code == status
    assert response.json()["error"] == error
    if part is not None:
        assert response.json()["message"].startswith(f"The {part} ")
