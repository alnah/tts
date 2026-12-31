import pytest

from tts import text as tts_text


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "zéro"),
        (1, "un"),
        (17, "dix-sept"),
        (21, "vingt et un"),
        (70, "soixante-dix"),
        (71, "soixante et onze"),
        (80, "quatre-vingts"),
        (81, "quatre-vingt-un"),
        (99, "quatre-vingt-dix-neuf"),
        (100, "cent"),
        (200, "deux cents"),
        (201, "deux cent un"),
        (1000, "mille"),
        (1001, "mille un"),
        (2000, "deux mille"),
        (1000000, "un million"),
        (2000000, "deux millions"),
        (-5, "moins cinq"),
    ],
)
def test_fr_number(value: int, expected: str) -> None:
    assert tts_text.fr_number(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1, "premier"),
        (2, "deuxième"),
        (5, "cinquième"),
        (9, "neuvième"),
        (21, "vingt et unième"),
        (80, "quatre-vingtième"),
    ],
)
def test_fr_ordinal(value: int, expected: str) -> None:
    assert tts_text.fr_ordinal(value) == expected


def test_say_digits() -> None:
    assert tts_text.say_digits("13007") == "un trois zéro zéro sept"


def test_say_phone() -> None:
    assert tts_text.say_phone("0612345678") == "zéro six, douze, trente-quatre, cinquante-six, soixante-dix-huit"


def test_say_phone_short() -> None:
    assert tts_text.say_phone("123") == "un deux trois"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "06 12 34 56 78",
            "zéro six, douze, trente-quatre, cinquante-six, soixante-dix-huit",
        ),
        ("1 3 0 0 7", "un trois zéro zéro sept"),
        ("zoe.martin@example.com", "zoe point martin arobase example point com"),
        ("meeting", "meeting"),
        ("12 rue des Lilas", "douze rue des Lilas"),
        ("3,5", "trois virgule cinq"),
        ("1er", "premier"),
    ],
)
def test_expand_spoken_forms(text: str, expected: str) -> None:
    assert tts_text.expand_spoken_forms(text) == expected


def test_normalize_strips_markdown() -> None:
    raw = "# Title\n\n- item *one*\n\n**bold** line"
    assert tts_text.normalize(raw) == "Title\n\nitem one\n\nbold line"


def test_normalize_keeps_paragraph_breaks() -> None:
    assert tts_text.normalize("one\n\n\ntwo") == "one\n\ntwo"


def test_accent_warning_flags_ascii_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert tts_text.accent_warning(text) is not None


def test_accent_warning_ignores_accented_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert tts_text.accent_warning(text + "é") is None


def test_accent_warning_ignores_short_text() -> None:
    assert tts_text.accent_warning("le la les") is None


def test_split_chunks_respects_target() -> None:
    text = "First sentence. Second sentence. Third sentence."
    chunks = tts_text.split_chunks(text, target=30, hard_max=100)
    assert len(chunks) >= 2
    assert all(not para_break for _, para_break in chunks)
    assert " ".join(chunk for chunk, _ in chunks) == text


def test_split_chunks_marks_paragraph_breaks() -> None:
    chunks = tts_text.split_chunks("One.\n\nTwo.", target=100, hard_max=100)
    assert chunks[1][1] is True


def test_split_chunks_hard_max() -> None:
    long_sentence = "mot " * 50 + "."
    chunks = tts_text.split_chunks(long_sentence, target=50, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)
