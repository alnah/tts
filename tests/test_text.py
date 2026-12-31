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
        (80000, "quatre-vingt mille"),
        (200000, "deux cent mille"),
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
        (200, "deux centième"),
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


def test_expand_spoken_forms_handles_edge_forms() -> None:
    assert tts_text.expand_spoken_forms("-5", "french") == "moins cinq"
    assert tts_text.expand_spoken_forms("1 234,56", "french") == ("mille deux cent trente-quatre virgule cinq six")
    assert tts_text.expand_spoken_forms("1 300 euros", "french") == "mille trois cents euros"
    assert tts_text.expand_spoken_forms("10h30", "french") == "dix heures trente"
    assert tts_text.expand_spoken_forms("192.168.1.1", "english") == "192.168.1.1"
    assert tts_text.expand_spoken_forms("v1.2.3", "english") == "v1.2.3"


def test_expand_spoken_forms_preserves_paragraphs() -> None:
    assert tts_text.expand_spoken_forms("Bonjour 12.\n\nSalut 13.", "french") == ("Bonjour douze.\n\nSalut treize.")


def test_normalize_strips_markdown() -> None:
    raw = "# Title\n\n- item *one*\n\n**bold** line"
    assert tts_text.normalize(raw) == "Title\n\nitem one\n\nbold line"


def test_normalize_handles_markdown_constructs() -> None:
    raw = """# Title

See [the docs](https://example.com/a) and ![cover](cover.png).

```python
print("skip")
```

---

| Name | Value |
| --- | ---: |
| A | 1 |
"""
    assert tts_text.normalize(raw) == ("Title\n\nSee the docs and cover.\n\nName Value\nA 1")


def test_normalize_keeps_intraword_underscores() -> None:
    raw = "zoe_martin@example.com snake_case _italic_ __bold__"
    assert tts_text.normalize(raw) == "zoe_martin@example.com snake_case italic bold"


def test_normalize_keeps_paragraph_breaks() -> None:
    assert tts_text.normalize("one\n\n\ntwo") == "one\n\ntwo"


def test_accent_warning_flags_ascii_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert tts_text.accent_warning(text) is not None


def test_accent_warning_ignores_accented_french() -> None:
    text = "le la les de des du et est un une dans pour que qui pas avec sur au aux ce cette il elle " * 4
    assert tts_text.accent_warning(text + "é") is None


def test_accent_warning_flags_short_text() -> None:
    assert tts_text.accent_warning("Bonjour tout le monde") is not None


def test_accent_warning_accepts_decomposed_accents() -> None:
    assert tts_text.accent_warning("Bonjour, e\u0301cole.") is None


def test_split_chunks_respects_target() -> None:
    text = "First sentence. Second sentence. Third sentence."
    chunks = tts_text.split_chunks(text, target=30, hard_max=100)
    assert len(chunks) >= 2
    assert all(not para_break for _, para_break in chunks)
    assert " ".join(chunk for chunk, _ in chunks) == text


def test_split_chunks_marks_paragraph_breaks() -> None:
    chunks = tts_text.split_chunks("One.\n\nTwo.", target=100, hard_max=100)
    assert chunks[1][1] is True


def test_split_chunks_preserves_internal_dots() -> None:
    text = (
        "Pi vaut 3.14 environ. Contact zoe.martin@example.com ou https://example.com/a.b maintenant. M. Dupont arrive."
    )
    chunks = tts_text.split_chunks(text, target=1, hard_max=500)
    assert [chunk for chunk, _ in chunks] == [
        "Pi vaut 3.14 environ.",
        "Contact zoe.martin@example.com ou https://example.com/a.b maintenant.",
        "M. Dupont arrive.",
    ]


def test_split_chunks_hard_max() -> None:
    long_sentence = "mot " * 50 + "."
    chunks = tts_text.split_chunks(long_sentence, target=50, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)


def test_split_chunks_hard_max_splits_long_tokens() -> None:
    chunks = tts_text.split_chunks("x" * 150 + ".", target=50, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)
    assert "".join(chunk for chunk, _ in chunks) == "x" * 150 + "."


def test_split_chunks_hard_max_after_comma_split() -> None:
    sentence = ", ".join(["a" * 70, "b" * 80]) + "."
    chunks = tts_text.split_chunks(sentence, target=50, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)


def test_split_chunks_hard_max_with_large_target() -> None:
    chunks = tts_text.split_chunks("mot " * 40 + ".", target=500, hard_max=60)
    assert all(len(chunk) <= 60 for chunk, _ in chunks)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("fr", "french"),
        ("fr-FR", "french"),
        ("en", "english"),
        ("es", "spanish"),
        ("pt-br", "portuguese"),
        ("pt_BR", "portuguese"),
        ("auto", "auto"),
    ],
)
def test_normalize_language_aliases(raw: str, expected: str) -> None:
    assert tts_text.normalize_language(raw) == expected


def test_normalize_language_rejects_unknown() -> None:
    with pytest.raises(ValueError, match="unsupported language"):
        tts_text.normalize_language("german")


@pytest.mark.parametrize(
    ("n", "lang", "expected"),
    [
        (21, "english", "twenty-one"),
        (101, "english", "one hundred one"),
        (1000, "english", "one thousand"),
        (1_000_000, "english", "one million"),
        (21, "spanish", "veintiuno"),
        (31, "spanish", "treinta y uno"),
        (101, "spanish", "ciento uno"),
        (1_000_000, "spanish", "un millón"),
        (21000, "spanish", "veintiún mil"),
        (31000, "spanish", "treinta y un mil"),
        (21, "portuguese", "vinte e um"),
        (101, "portuguese", "cento e um"),
        (1001, "portuguese", "mil e um"),
        (1_000_000, "portuguese", "um milhão"),
        (1_000_000_000, "portuguese", "um bilhão"),
        (2_000_000_000, "portuguese", "dois bilhões"),
    ],
)
def test_number_to_words_languages(n: int, lang: str, expected: str) -> None:
    assert tts_text.number_to_words(n, lang) == expected


@pytest.mark.parametrize(
    ("n", "lang", "expected"),
    [
        (1, "english", "first"),
        (21, "english", "twenty-first"),
        (100, "english", "one hundredth"),
        (1, "spanish", "primero"),
        (5, "spanish", "quinto"),
        (11, "spanish", "undécimo"),
        (21, "spanish", "vigésimo primero"),
        (1, "portuguese", "primeiro"),
        (11, "portuguese", "décimo primeiro"),
        (21, "portuguese", "vigésimo primeiro"),
    ],
)
def test_ordinal_to_words_languages(n: int, lang: str, expected: str) -> None:
    assert tts_text.ordinal_to_words(n, lang) == expected


@pytest.mark.parametrize(
    ("source", "lang", "expected"),
    [
        ("21st and 3.5", "english", "twenty-first and three point five"),
        ("El 21 de mayo, 3,5 kg", "spanish", "El veintiuno de mayo, tres coma cinco kg"),
        ("21 de maio, 3,5 kg", "portuguese", "vinte e um de maio, três vírgula cinco kg"),
        ("1º", "spanish", "primero"),
        ("1.º", "spanish", "primero"),
        ("11º", "spanish", "undécimo"),
        ("1º", "portuguese", "primeiro"),
        ("1.º", "portuguese", "primeiro"),
        ("11º", "portuguese", "décimo primeiro"),
        ("100º", "spanish", "100º"),
    ],
)
def test_expand_spoken_forms_languages(source: str, lang: str, expected: str) -> None:
    assert tts_text.expand_spoken_forms(source, lang) == expected


def test_five_digit_numbers_followed_by_units_are_not_postal_codes() -> None:
    assert tts_text.expand_spoken_forms("12000 euros", "french") == "douze mille euros"
    assert tts_text.expand_spoken_forms("12000 personas", "spanish") == "doce mil personas"
    assert tts_text.expand_spoken_forms("12000 pessoas", "portuguese") == "doze mil pessoas"
    assert tts_text.expand_spoken_forms("12000 people", "english") == "twelve thousand people"


def test_say_digits_languages() -> None:
    assert tts_text.say_digits("07", "english") == "zero seven"
    assert tts_text.say_digits("07", "spanish") == "cero siete"
    assert tts_text.say_digits("07", "portuguese") == "zero sete"


def test_accent_warning_language_specific() -> None:
    english = "the and of to in for with on at by from " * 10
    assert tts_text.accent_warning(english, "english") is None
    spanish = "el la los las de del que y en un una por para con no " * 6
    assert tts_text.accent_warning(spanish, "spanish") is not None
    assert tts_text.accent_warning(spanish + "ñ", "spanish") is None
    portuguese = "o a os as de do da dos das que e em no na um uma para com nao " * 6
    assert tts_text.accent_warning(portuguese, "portuguese") is not None
    assert tts_text.accent_warning(portuguese + "ã", "portuguese") is None


@pytest.mark.parametrize(
    ("source", "lang", "expected"),
    [
        ("+1 555 123 4567", "english", "plus one five five five one two three four five six seven"),
        ("+34 612 345 678", "spanish", "más tres cuatro seis uno dos tres cuatro cinco seis siete ocho"),
        ("+55 11 91234-5678", "portuguese", "mais cinco cinco um um nove um dois três quatro cinco seis sete oito"),
        ("12345-678", "portuguese", "um dois três quatro cinco seis sete oito"),
    ],
)
def test_expand_spoken_forms_phone_and_postal(source: str, lang: str, expected: str) -> None:
    assert tts_text.expand_spoken_forms(source, lang) == expected
