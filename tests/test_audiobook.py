from pathlib import Path

import numpy as np
import pytest

import audiobook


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
    assert audiobook.fr_number(value) == expected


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
    assert audiobook.fr_ordinal(value) == expected


def test_say_digits() -> None:
    assert audiobook.say_digits("13007") == "un trois zéro zéro sept"


def test_say_phone() -> None:
    assert audiobook.say_phone("0612345678") == "zéro six, douze, trente-quatre, cinquante-six, soixante-dix-huit"


def test_say_phone_short() -> None:
    assert audiobook.say_phone("123") == "un deux trois"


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
    assert audiobook.expand_spoken_forms(text) == expected


def test_normalize_strips_markdown() -> None:
    raw = "# Title\n\n- item *one*\n\n**bold** line"
    assert audiobook.normalize(raw) == "Title\n\nitem one\n\nbold line"


def test_normalize_keeps_paragraph_breaks() -> None:
    assert audiobook.normalize("one\n\n\ntwo") == "one\n\ntwo"


def test_accent_warning_flags_ascii_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert audiobook.accent_warning(text) is not None


def test_accent_warning_ignores_accented_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert audiobook.accent_warning(text + "é") is None


def test_accent_warning_ignores_short_text() -> None:
    assert audiobook.accent_warning("le la les") is None


def test_split_chunks_respects_target() -> None:
    text = "First sentence. Second sentence. Third sentence."
    chunks = audiobook.split_chunks(text, target=30, hard_max=100)
    assert len(chunks) >= 2
    assert all(not para_break for _, para_break in chunks)
    assert " ".join(chunk for chunk, _ in chunks) == text


def test_split_chunks_marks_paragraph_breaks() -> None:
    chunks = audiobook.split_chunks("One.\n\nTwo.", target=100, hard_max=100)
    assert chunks[1][1] is True


def test_split_chunks_hard_max() -> None:
    long_sentence = "mot " * 50 + "."
    chunks = audiobook.split_chunks(long_sentence, target=50, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)


def test_chunk_token_cap() -> None:
    assert audiobook.chunk_token_cap("") == 128
    assert audiobook.chunk_token_cap("a" * 100) == 284


def test_synthesize_chunk_generates_and_writes(tmp_path: Path) -> None:
    calls: list[tuple[str, int]] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        calls.append((chunk, max_tokens))
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    data, cached = audiobook.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert data.shape == (4,)
    assert calls == [("Bonjour.", audiobook.chunk_token_cap("Bonjour."))]
    assert part.exists()


def test_synthesize_chunk_reuses_cache(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    audiobook.synthesize_chunk(part, "Bonjour.", generate, 24000)
    data, cached = audiobook.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is True
    assert data.shape == (4,)
    assert calls == 1


def test_synthesize_chunk_overwrite_regenerates(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    audiobook.synthesize_chunk(part, "Bonjour.", generate, 24000)
    _, cached = audiobook.synthesize_chunk(part, "Bonjour.", generate, 24000, overwrite=True)
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_max_tokens_override(tmp_path: Path) -> None:
    seen: list[int] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        seen.append(max_tokens)
        return np.ones(4, dtype=np.float32)

    audiobook.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000, max_tokens=512)
    assert seen == [512]


def test_synthesize_chunk_rejects_empty_audio(tmp_path: Path) -> None:
    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        return np.zeros(0, dtype=np.float32)

    with pytest.raises(ValueError, match="empty audio"):
        audiobook.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000)


def test_concat_chunks_inserts_pause() -> None:
    first = np.ones(10, dtype=np.float32)
    second = np.full(20, 2.0, dtype=np.float32)
    out = audiobook.concat_chunks(
        [(first, False), (second, False)],
        sample_rate=10,
        pause_seconds=1.0,
        paragraph_pause_seconds=2.0,
    )
    assert out.shape == (40,)
    assert np.all(out[10:20] == 0)


def test_concat_chunks_inserts_paragraph_pause() -> None:
    first = np.ones(10, dtype=np.float32)
    second = np.full(20, 2.0, dtype=np.float32)
    out = audiobook.concat_chunks(
        [(first, False), (second, True)],
        sample_rate=10,
        pause_seconds=1.0,
        paragraph_pause_seconds=2.0,
    )
    assert out.shape == (50,)
    assert np.all(out[10:30] == 0)


def test_concat_chunks_single_and_empty() -> None:
    single = np.ones(10, dtype=np.float32)
    assert audiobook.concat_chunks([(single, False)], 10, 1.0, 2.0).shape == (10,)
    assert audiobook.concat_chunks([], 10, 1.0, 2.0).shape == (0,)
