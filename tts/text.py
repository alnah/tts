"""Text normalisation, spoken forms, and chunk planning for Qwen3-TTS."""

from __future__ import annotations

import re

LIST_PREFIX_RE = re.compile(r"^\s*(?:[-*+\u2022]|\d+[.)])\s+")
MARKDOWN_RE = re.compile(r"[*`#>]+")
UNDERSCORE_EMPHASIS_RE = re.compile(r"(?<!\w)_+|_+(?!\w)")
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")
HORIZONTAL_RULE_RE = re.compile(r"^\s*(?:[-*_]\s*){3,}$")
TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$")
DIACRITICS_RE = re.compile(r"[\u00e0-\u00ff\u0153\u00c0-\u0178]")
FRENCH_WORDS_RE = re.compile(
    r"\b(?:le|la|les|de|des|du|et|est|un|une|dans|pour|que|qui|pas|avec|sur|au|aux|ce|cette|il|elle)\b",
    re.IGNORECASE,
)
SPANISH_WORDS_RE = re.compile(
    r"\b(?:el|la|los|las|de|del|que|y|en|un|una|por|para|con|no|se|su|sus|al|lo|como|mas|pero|es|son)\b",
    re.IGNORECASE,
)
PORTUGUESE_WORDS_RE = re.compile(
    r"\b(?:o|a|os|as|de|do|da|dos|das|que|e|em|no|na|um|uma|para|com|nao|por|seu|sua|mais|mas|como|ao)\b",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?:\+33|0033|0)[\s.-]?\d(?:[\s.-]?\d){8}\b")
EN_PHONE_RE = re.compile(r"(?<!\w)(?:\+1[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]?\d{3}[\s.-]?\d{4}\b")
ES_PHONE_RE = re.compile(r"(?<!\w)(?:\+34[\s.-]?)?(?:\d{3}[\s.-]?){2}\d{3}\b")
PT_PHONE_RE = re.compile(r"(?<!\w)(?:\+55[\s.-]?)?(?:\(\d{2}\)|\d{2})[\s.-]?9?\d{4}[\s.-]?\d{4}\b")
POSTAL_RE = re.compile(r"(?<![\d.,])\d{5}(?![\d.,])")
POSTAL_UNIT_RE = re.compile(
    r"^\s*(?:[€$£]|(?:"
    r"euros?|dollars?|livres?|reais|pesos|personnes?|personas?|pessoas?|"
    r"habitants?|habitantes?|people|persons?|years?|ans?|a\u00f1os?|anos?|"
    r"km|kilos?|kg|metres?|metros?|meters?|miles?|millas?|milhas?"
    r")\b)",
    re.IGNORECASE,
)
CEP_RE = re.compile(r"(?<!\d)\d{5}-\d{3}(?!\d)")
DECIMAL_RE = re.compile(r"(?<!\d)(\d+),(\d+)(?!\d)")
EN_DECIMAL_RE = re.compile(r"(?<!\d)(\d+)\.(\d+)(?!\d)")
GROUPED_DECIMAL_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:[ \u00a0\u202f]\d{3})+),(\d+)(?!\d)")
GROUPED_DECIMAL_EN_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:[ \u00a0\u202f]\d{3})+)\.(\d+)(?!\d)")
GROUPED_INT_RE = re.compile(r"(?<![\d.,])\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?![\d.,])")
TIME_RE = re.compile(r"(?<!\w)(\d{1,2})h(\d{2})?(?!\w)")
NEGATIVE_SIGN_RE = re.compile(r"(?<![\w.,])-(?=\d)")
INTEGER_RE = re.compile(r"(?<![\w.,])\d+(?!\w|[.,]\d|[.,]?[\u00ba\u00aa])")

CLOSING_PUNCTUATION = "\"'\u00bb)]"
ABBREVIATIONS = frozenset(
    {
        "art",
        "av",
        "bd",
        "cf",
        "ch",
        "dr",
        "dra",
        "env",
        "etc",
        "ex",
        "fig",
        "m",
        "mlle",
        "mm",
        "mme",
        "mr",
        "mrs",
        "ms",
        "no",
        "p",
        "pp",
        "pr",
        "prof",
        "sr",
        "sra",
        "srta",
        "st",
        "ste",
        "vol",
        "vs",
    }
)

SUPPORTED_LANGUAGES = ("french", "english", "spanish", "portuguese")
LANGUAGE_ALIASES = {
    "fr": "french",
    "fra": "french",
    "français": "french",
    "en": "english",
    "eng": "english",
    "es": "spanish",
    "spa": "spanish",
    "pt": "portuguese",
    "por": "portuguese",
    "pt-br": "portuguese",
    "pt_br": "portuguese",
    "portuguese-br": "portuguese",
    "brazilian-portuguese": "portuguese",
}


def normalize_language(lang: str) -> str:
    """Validate a language name and map common aliases to model codes."""
    value = lang.strip().lower().replace("_", "-")
    if value == "auto":
        return value
    value = LANGUAGE_ALIASES.get(value, value)
    if value not in SUPPORTED_LANGUAGES:
        value = LANGUAGE_ALIASES.get(value.split("-")[0], value)
    if value not in SUPPORTED_LANGUAGES:
        allowed = ", ".join(SUPPORTED_LANGUAGES)
        raise ValueError(f"unsupported language: {lang!r}; use auto, {allowed}, or a known alias")
    return value


def _language(lang: str) -> str:
    code = normalize_language(lang)
    if code == "auto":
        raise ValueError("an explicit language is required for spoken forms")
    return code


_UNITS = [
    "zéro",
    "un",
    "deux",
    "trois",
    "quatre",
    "cinq",
    "six",
    "sept",
    "huit",
    "neuf",
    "dix",
    "onze",
    "douze",
    "treize",
    "quatorze",
    "quinze",
    "seize",
    "dix-sept",
    "dix-huit",
    "dix-neuf",
]
_TENS = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}

_DIGITS = {
    "french": _UNITS[:10],
    "english": ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"],
    "spanish": ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve"],
    "portuguese": ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove"],
}

_EN_UNITS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
]
_EN_TENS = {
    20: "twenty",
    30: "thirty",
    40: "forty",
    50: "fifty",
    60: "sixty",
    70: "seventy",
    80: "eighty",
    90: "ninety",
}
_ES_UNITS = [
    "cero",
    "uno",
    "dos",
    "tres",
    "cuatro",
    "cinco",
    "seis",
    "siete",
    "ocho",
    "nueve",
    "diez",
    "once",
    "doce",
    "trece",
    "catorce",
    "quince",
    "dieciséis",
    "diecisiete",
    "dieciocho",
    "diecinueve",
]
_ES_TWENTIES = {
    20: "veinte",
    21: "veintiuno",
    22: "veintidós",
    23: "veintitrés",
    24: "veinticuatro",
    25: "veinticinco",
    26: "veintiséis",
    27: "veintisiete",
    28: "veintiocho",
    29: "veintinueve",
}
_ES_TENS = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta", 90: "noventa"}
_ES_HUNDREDS = {
    100: "cien",
    200: "doscientos",
    300: "trescientos",
    400: "cuatrocientos",
    500: "quinientos",
    600: "seiscientos",
    700: "setecientos",
    800: "ochocientos",
    900: "novecientos",
}
_PT_UNITS = [
    "zero",
    "um",
    "dois",
    "três",
    "quatro",
    "cinco",
    "seis",
    "sete",
    "oito",
    "nove",
    "dez",
    "onze",
    "doze",
    "treze",
    "quatorze",
    "quinze",
    "dezesseis",
    "dezessete",
    "dezoito",
    "dezenove",
]
_PT_TENS = {
    20: "vinte",
    30: "trinta",
    40: "quarenta",
    50: "cinquenta",
    60: "sessenta",
    70: "setenta",
    80: "oitenta",
    90: "noventa",
}
_PT_HUNDREDS = {
    100: "cem",
    200: "duzentos",
    300: "trezentos",
    400: "quatrocentos",
    500: "quinhentos",
    600: "seiscentos",
    700: "setecentos",
    800: "oitocentos",
    900: "novecentos",
}
_ES_ORDINALS = {
    1: "primero",
    2: "segundo",
    3: "tercero",
    4: "cuarto",
    5: "quinto",
    6: "sexto",
    7: "séptimo",
    8: "octavo",
    9: "noveno",
    10: "décimo",
}
_ES_ORDINAL_TEENS = {
    11: "undécimo",
    12: "duodécimo",
    13: "decimotercero",
    14: "decimocuarto",
    15: "decimoquinto",
    16: "decimosexto",
    17: "decimoséptimo",
    18: "decimoctavo",
    19: "decimonoveno",
}
_ES_ORDINAL_TENS = {
    20: "vigésimo",
    30: "trigésimo",
    40: "cuadragésimo",
    50: "quincuagésimo",
    60: "sexagésimo",
    70: "septuagésimo",
    80: "octogésimo",
    90: "nonagésimo",
}
_PT_ORDINAL_TENS = {
    20: "vigésimo",
    30: "trigésimo",
    40: "quadragésimo",
    50: "quinquagésimo",
    60: "sexagésimo",
    70: "septuagésimo",
    80: "octogésimo",
    90: "nonagésimo",
}
_PT_ORDINALS = {
    1: "primeiro",
    2: "segundo",
    3: "terceiro",
    4: "quarto",
    5: "quinto",
    6: "sexto",
    7: "sétimo",
    8: "oitavo",
    9: "nono",
    10: "décimo",
}


def _fr_below_100(n: int) -> str:
    if n < 20:
        return _UNITS[n]
    if n < 70:
        tens, unit = divmod(n, 10)
        base = _TENS[tens * 10]
        if unit == 0:
            return base
        if unit == 1:
            return f"{base} et un"
        return f"{base}-{_UNITS[unit]}"
    if n < 80:
        rest = n - 60
        if rest == 11:
            return "soixante et onze"
        return f"soixante-{_fr_below_100(rest)}"
    rest = n - 80
    if rest == 0:
        return "quatre-vingts"
    return f"quatre-vingt-{_fr_below_100(rest)}"


def _fr_below_1000(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append("cent" if hundreds == 1 else f"{_UNITS[hundreds]} cent")
        if rest == 0 and hundreds > 1:
            parts[-1] = f"{parts[-1]}s"
    if rest:
        parts.append(_fr_below_100(rest))
    return " ".join(parts)


def fr_number(n: int) -> str:
    """Spell an integer in French (0 to 999,999,999)."""
    if n < 0:
        return f"moins {fr_number(-n)}"
    if n == 0:
        return "zéro"
    if n < 1000:
        return _fr_below_1000(n)
    for value, label in ((1_000_000_000, "milliard"), (1_000_000, "million"), (1000, "mille")):
        if n >= value:
            count, rest = divmod(n, value)
            if value == 1000:
                if count == 1:
                    head = ""
                else:
                    count_words = fr_number(count)
                    if count_words.endswith(("cents", "vingts")):
                        count_words = count_words[:-1]
                    head = f"{count_words} "
                word = "mille"
            else:
                head = f"{fr_number(count)} "
                word = label if count == 1 else f"{label}s"
            tail = f" {fr_number(rest)}" if rest else ""
            return f"{head}{word}{tail}".strip()
    return _fr_below_1000(n)


def fr_ordinal(n: int) -> str:
    """Spell an ordinal in French: 1 -> premier, 5 -> cinquième, 21 -> vingt et unième."""
    if n == 1:
        return "premier"
    words = fr_number(n)
    if words.endswith("cinq"):
        return f"{words[:-4]}cinquième"
    if words.endswith("neuf"):
        return f"{words[:-4]}neuvième"
    if words.endswith(("cents", "millions", "milliards")):
        return f"{words[:-1]}ième"
    if words.endswith("vingts"):
        return f"{words[:-1]}ième"
    if words.endswith("et un"):
        return f"{words}ième"
    if words.endswith("un"):
        return f"{words[:-2]}unième"
    if words.endswith("e"):
        return f"{words[:-1]}ième"
    return f"{words}ième"


def _en_below_100(n: int) -> str:
    if n < 20:
        return _EN_UNITS[n]
    tens, unit = divmod(n, 10)
    base = _EN_TENS[tens * 10]
    return base if unit == 0 else f"{base}-{_EN_UNITS[unit]}"


def _en_below_1000(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(f"{_EN_UNITS[hundreds]} hundred")
    if rest:
        parts.append(_en_below_100(rest))
    return " ".join(parts)


def en_number(n: int) -> str:
    """Spell an integer in English."""
    if n < 0:
        return f"minus {en_number(-n)}"
    if n == 0:
        return "zero"
    if n < 1000:
        return _en_below_1000(n)
    for value, label in ((1_000_000_000, "billion"), (1_000_000, "million"), (1000, "thousand")):
        if n >= value:
            count, rest = divmod(n, value)
            head = f"{en_number(count)} {label}"
            tail = f" {en_number(rest)}" if rest else ""
            return f"{head}{tail}"
    return _en_below_1000(n)


def en_ordinal(n: int) -> str:
    """Spell an ordinal in English: 1 -> first, 21 -> twenty-first."""
    if n <= 0:
        return en_number(n)
    words = en_number(n)
    parts = re.split(r"(\s+|-)", words)
    for index in range(len(parts) - 1, -1, -1):
        token = parts[index]
        if not token or not token.isalpha():
            continue
        irregular = {
            "one": "first",
            "two": "second",
            "three": "third",
            "five": "fifth",
            "eight": "eighth",
            "nine": "ninth",
            "twelve": "twelfth",
        }
        if token in irregular:
            parts[index] = irregular[token]
        elif token.endswith("y"):
            parts[index] = f"{token[:-1]}ieth"
        else:
            parts[index] = f"{token}th"
        break
    return "".join(parts)


def _es_below_100(n: int) -> str:
    if n < 20:
        return _ES_UNITS[n]
    if n in _ES_TWENTIES:
        return _ES_TWENTIES[n]
    tens, unit = divmod(n, 10)
    base = _ES_TENS[tens * 10]
    return base if unit == 0 else f"{base} y {_ES_UNITS[unit]}"


def _es_below_1000(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if hundreds == 0:
        return _es_below_100(rest)
    if hundreds == 1 and rest == 0:
        return "cien"
    prefix = "ciento" if hundreds == 1 else _ES_HUNDREDS[hundreds * 100]
    return prefix if rest == 0 else f"{prefix} {_es_below_100(rest)}"


def _es_before_noun(n: int) -> str:
    word = es_number(n)
    if word == "veintiuno":
        return "veintiún"
    if word.endswith("uno"):
        return f"{word[:-3]}un"
    return word


def es_number(n: int) -> str:
    """Spell an integer in Spanish."""
    if n < 0:
        return f"menos {es_number(-n)}"
    if n == 0:
        return "cero"
    if n < 1000:
        return _es_below_1000(n)
    if n >= 1_000_000:
        count, rest = divmod(n, 1_000_000)
        head = "un millón" if count == 1 else f"{_es_before_noun(count)} millones"
        return head if rest == 0 else f"{head} {es_number(rest)}"
    count, rest = divmod(n, 1000)
    head = "mil" if count == 1 else f"{_es_before_noun(count)} mil"
    return head if rest == 0 else f"{head} {es_number(rest)}"


def es_ordinal(n: int) -> str | None:
    """Spell a Spanish ordinal below one hundred."""
    if n in _ES_ORDINALS:
        return _ES_ORDINALS[n]
    if n in _ES_ORDINAL_TEENS:
        return _ES_ORDINAL_TEENS[n]
    if n < 20 or n > 99:
        return None
    tens, unit = divmod(n, 10)
    base = _ES_ORDINAL_TENS.get(tens * 10)
    if base is None:
        return None
    return base if unit == 0 else f"{base} {_ES_ORDINALS[unit]}"


def _pt_below_100(n: int) -> str:
    if n < 20:
        return _PT_UNITS[n]
    tens, unit = divmod(n, 10)
    base = _PT_TENS[tens * 10]
    return base if unit == 0 else f"{base} e {_PT_UNITS[unit]}"


def _pt_below_1000(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if hundreds == 0:
        return _pt_below_100(rest)
    if hundreds == 1 and rest == 0:
        return "cem"
    prefix = "cento" if hundreds == 1 else _PT_HUNDREDS[hundreds * 100]
    return prefix if rest == 0 else f"{prefix} e {_pt_below_100(rest)}"


def pt_number(n: int) -> str:
    """Spell an integer in Brazilian Portuguese."""
    if n < 0:
        return f"menos {pt_number(-n)}"
    if n == 0:
        return "zero"
    if n < 1000:
        return _pt_below_1000(n)
    if n >= 1_000_000_000:
        count, rest = divmod(n, 1_000_000_000)
        head = "um bilhão" if count == 1 else f"{pt_number(count)} bilhões"
        return head if rest == 0 else f"{head} {pt_number(rest)}"
    if n >= 1_000_000:
        count, rest = divmod(n, 1_000_000)
        head = "um milhão" if count == 1 else f"{pt_number(count)} milhões"
        return head if rest == 0 else f"{head} {pt_number(rest)}"
    count, rest = divmod(n, 1000)
    head = "mil" if count == 1 else f"{pt_number(count)} mil"
    if rest == 0:
        return head
    joiner = " e " if rest < 100 or rest % 100 == 0 else " "
    return f"{head}{joiner}{pt_number(rest)}"


def pt_ordinal(n: int) -> str | None:
    """Spell a Portuguese ordinal below one hundred."""
    if n in _PT_ORDINALS:
        return _PT_ORDINALS[n]
    if 11 <= n <= 19:
        return f"décimo {_PT_ORDINALS[n - 10]}"
    if n < 20 or n > 99:
        return None
    tens, unit = divmod(n, 10)
    base = _PT_ORDINAL_TENS.get(tens * 10)
    if base is None:
        return None
    return base if unit == 0 else f"{base} {_PT_ORDINALS[unit]}"


def number_to_words(n: int, lang: str = "french") -> str:
    """Spell an integer in one of the supported languages."""
    code = _language(lang)
    if code == "french":
        return fr_number(n)
    if code == "english":
        return en_number(n)
    if code == "spanish":
        return es_number(n)
    return pt_number(n)


def ordinal_to_words(n: int, lang: str = "french") -> str | None:
    """Spell an ordinal in one of the supported languages."""
    code = _language(lang)
    if code == "french":
        return fr_ordinal(n)
    if code == "english":
        return en_ordinal(n)
    if code == "spanish":
        return es_ordinal(n)
    return pt_ordinal(n)


def say_digits(digits: str, lang: str = "french") -> str:
    """Read digits one by one, as for postal codes or phone numbers."""
    code = _language(lang)
    words = _DIGITS[code]
    return " ".join(words[int(d)] for d in digits if d.isdigit())


def say_phone(digits: str, lang: str = "french") -> str:
    """Read a phone number in the selected language."""
    code = _language(lang)
    if code != "french":
        return say_digits(digits, code)
    if len(digits) < 8:
        return say_digits(digits, code)
    lead = ""
    if len(digits) % 2:
        lead, digits = _UNITS[int(digits[0])], digits[1:]
    pairs = [digits[i : i + 2] for i in range(0, len(digits), 2)]
    spoken = [f"zéro {_UNITS[int(pair[1])]}" if pair[0] == "0" else fr_number(int(pair)) for pair in pairs]
    if lead:
        spoken.insert(0, lead)
    return ", ".join(spoken)


def _ordinal_re(lang: str) -> re.Pattern[str]:
    if lang == "french":
        return re.compile(r"\b(\d+)\.?(?:er|re|e|eme|ème)\b", re.IGNORECASE)
    if lang == "english":
        return re.compile(r"(?<!\w)(\d+)(?:st|nd|rd|th)(?!\w)", re.IGNORECASE)
    return re.compile(r"(?<!\w)(\d+)(?:\.?[\u00ba\u00aa]|er)(?!\w)", re.IGNORECASE)


def _is_embedded_number(text: str, start: int, end: int) -> bool:
    before = text[start - 1] if start > 0 else ""
    after = text[end] if end < len(text) else ""
    if before and (before.isalnum() or before == "_"):
        return True
    if after and (after.isalnum() or after == "_"):
        return True
    if start >= 2 and text[start - 1] == "." and text[start - 2].isdigit():
        return True
    return end + 1 < len(text) and text[end] == "." and text[end + 1].isdigit()


def expand_spoken_forms(text: str, lang: str = "french") -> str:
    """Rewrite emails, phones, numbers, and ordinals into spoken words."""
    code = _language(lang)
    words = {
        "french": {
            "dot": "point",
            "at": "arobase",
            "underscore": "tiret bas",
            "dash": "tiret",
            "decimal": "virgule",
            "plus": "plus",
            "minus": "moins",
        },
        "english": {
            "dot": "dot",
            "at": "at",
            "underscore": "underscore",
            "dash": "hyphen",
            "decimal": "point",
            "plus": "plus",
            "minus": "minus",
        },
        "spanish": {
            "dot": "punto",
            "at": "arroba",
            "underscore": "guion bajo",
            "dash": "guion",
            "decimal": "coma",
            "plus": "más",
            "minus": "menos",
        },
        "portuguese": {
            "dot": "ponto",
            "at": "arroba",
            "underscore": "sublinhado",
            "dash": "hífen",
            "decimal": "vírgula",
            "plus": "mais",
            "minus": "menos",
        },
    }[code]

    def email(match: re.Match[str]) -> str:
        local, _, domain = match.group(0).partition("@")
        local = (
            local.replace(".", f" {words['dot']} ")
            .replace("_", f" {words['underscore']} ")
            .replace("-", f" {words['dash']} ")
        )
        domain = domain.replace(".", f" {words['dot']} ").replace("-", f" {words['dash']} ")
        return f"{local} {words['at']} {domain}"

    def phone(match: re.Match[str]) -> str:
        target = match.group(0).strip()
        digits = re.sub(r"\D", "", target)
        if code == "french":
            if digits.startswith("0033"):
                digits = digits[2:]
            if digits.startswith("33") and len(digits) > 9:
                return f"plus trente-trois, {say_phone(digits[2:], code)}"
            return say_phone(digits, code)
        spoken = say_phone(digits, code)
        if target.startswith("+"):
            return f"{words['plus']} {spoken}"
        return spoken

    def postal(match: re.Match[str]) -> str:
        following = match.string[match.end() :]
        if POSTAL_UNIT_RE.match(following):
            return match.group(0)
        return say_digits(match.group(0), code)

    def ordinal(match: re.Match[str]) -> str:
        spoken = ordinal_to_words(int(match.group(1)), code)
        return spoken if spoken is not None else match.group(0)

    def decimal(match: re.Match[str]) -> str:
        if _is_embedded_number(match.string, *match.span()):
            return match.group(0)
        return f"{number_to_words(int(match.group(1)), code)} {words['decimal']} {say_digits(match.group(2), code)}"

    def grouped_decimal(match: re.Match[str]) -> str:
        whole = re.sub(r"\s", "", match.group(1))
        return f"{number_to_words(int(whole), code)} {words['decimal']} {say_digits(match.group(2), code)}"

    def grouped_integer(match: re.Match[str]) -> str:
        value = re.sub(r"\s", "", match.group(0))
        return number_to_words(int(value), code)

    def time(match: re.Match[str]) -> str:
        hour = int(match.group(1))
        minute = int(match.group(2)) if match.group(2) is not None else 0
        hour_words = number_to_words(hour, code)
        if code == "french":
            hour_label = "une heure" if hour == 1 else f"{hour_words} heures"
            return hour_label if minute == 0 else f"{hour_label} {number_to_words(minute, code)}"
        return hour_words if minute == 0 else f"{hour_words} {number_to_words(minute, code)}"

    def integer(match: re.Match[str]) -> str:
        if _is_embedded_number(match.string, *match.span()):
            return match.group(0)
        value = match.group(0)
        if len(value) > 9:
            return say_digits(value, code)
        return number_to_words(int(value), code)

    phone_re = {
        "french": PHONE_RE,
        "english": EN_PHONE_RE,
        "spanish": ES_PHONE_RE,
        "portuguese": PT_PHONE_RE,
    }[code]
    decimal_re = EN_DECIMAL_RE if code == "english" else DECIMAL_RE
    grouped_decimal_re = GROUPED_DECIMAL_EN_RE if code == "english" else GROUPED_DECIMAL_RE
    ordinal_re = _ordinal_re(code)

    def expand_paragraph(paragraph: str) -> str:
        paragraph = EMAIL_RE.sub(email, paragraph)
        paragraph = phone_re.sub(phone, paragraph)
        if code == "portuguese":
            paragraph = CEP_RE.sub(lambda match: say_digits(re.sub(r"\D", "", match.group(0)), code), paragraph)
        paragraph = POSTAL_RE.sub(postal, paragraph)
        paragraph = ordinal_re.sub(ordinal, paragraph)
        paragraph = NEGATIVE_SIGN_RE.sub(f"{words['minus']} ", paragraph)
        paragraph = TIME_RE.sub(time, paragraph)
        paragraph = grouped_decimal_re.sub(grouped_decimal, paragraph)
        paragraph = decimal_re.sub(decimal, paragraph)
        paragraph = GROUPED_INT_RE.sub(grouped_integer, paragraph)
        paragraph = INTEGER_RE.sub(integer, paragraph)
        return re.sub(r"\s+", " ", paragraph).strip()

    paragraphs: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        expanded_lines = [expand_paragraph(line) for line in block.splitlines() if line.strip()]
        expanded = " ".join(line for line in expanded_lines if line)
        if expanded:
            paragraphs.append(expanded)
    return "\n\n".join(paragraphs)


def normalize(text: str) -> str:
    """Strip markdown noise and collapse whitespace, keeping paragraph breaks."""
    lines: list[str] = []
    fence: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if fence is not None:
            if line.startswith(fence):
                fence = None
            continue
        if not line:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        if line.startswith("```") or line.startswith("~~~"):
            fence = line[:3]
            continue
        if HORIZONTAL_RULE_RE.match(line) or TABLE_SEPARATOR_RE.match(line):
            continue
        line = IMAGE_RE.sub(lambda match: match.group(1), line)
        line = LINK_RE.sub(lambda match: match.group(1), line)
        if "|" in line:
            line = line.replace("|", " ")
        line = LIST_PREFIX_RE.sub("", line)
        line = MARKDOWN_RE.sub("", line)
        line = UNDERSCORE_EMPHASIS_RE.sub("", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def accent_warning(text: str, lang: str = "french") -> str | None:
    """Flag text stripped of diacritics in languages that need them."""
    code = normalize_language(lang)
    if code not in ("french", "spanish", "portuguese"):
        return None
    if len(text) < 200 or DIACRITICS_RE.search(text):
        return None
    words_re = {"french": FRENCH_WORDS_RE, "spanish": SPANISH_WORDS_RE, "portuguese": PORTUGUESE_WORDS_RE}[code]
    if len(words_re.findall(text)) < 20:
        return None
    names = {"french": "French", "spanish": "Spanish", "portuguese": "Portuguese"}
    return (
        f"warning: input looks like {names[code]} but has zero diacritics; "
        "pronunciation will follow the raw spelling. Check that the source file is UTF-8 with real accents."
    )


def _is_abbreviation(text: str, dot_index: int) -> bool:
    prefix = text[:dot_index].rstrip()
    if re.search(r"(?:[A-Za-z]\.)+[A-Za-z]$", prefix):
        return True
    match = re.search(r"([A-Za-z\u00c0-\u0178]+)$", prefix)
    if match is None:
        return False
    token = match.group(1)
    if len(token) == 1 and token.isupper():
        return True
    return token.lower() in ABBREVIATIONS


def _split_sentences(paragraph: str) -> list[str]:
    sentences: list[str] = []
    start = 0
    index = 0
    length = len(paragraph)
    while index < length:
        char = paragraph[index]
        if char not in ".!?\u2026":
            index += 1
            continue
        end = index + 1
        while end < length and paragraph[end] in ".!?\u2026":
            end += 1
        close = end
        while close < length and paragraph[close] in CLOSING_PUNCTUATION:
            close += 1
        if close < length and not paragraph[close].isspace():
            index = end
            continue
        if char == "." and end == index + 1 and _is_abbreviation(paragraph, index):
            index = end
            continue
        sentence = paragraph[start:close].strip()
        if sentence:
            sentences.append(sentence)
        while close < length and paragraph[close].isspace():
            close += 1
        start = close
        index = close
    tail = paragraph[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def _split_long_piece(piece: str, hard_max: int) -> list[str]:
    pieces: list[str] = []
    current = ""
    for word in piece.split():
        while len(word) > hard_max:
            if current:
                pieces.append(current)
                current = ""
            pieces.append(word[:hard_max])
            word = word[hard_max:]
        if not word:
            continue
        candidate = f"{current} {word}".strip() if current else word
        if current and len(candidate) > hard_max:
            pieces.append(current)
            current = word
        else:
            current = candidate
    if current:
        pieces.append(current)
    return pieces


def split_chunks(text: str, target: int, hard_max: int) -> list[tuple[str, bool]]:
    """Group sentences into chunks of about `target` characters.

    Returns a list of (chunk_text, paragraph_break_before) tuples.
    """
    chunks: list[tuple[str, bool]] = []
    pending_para_break = False
    limit = min(target, hard_max)
    for paragraph in text.split("\n"):
        paragraph = paragraph.strip()
        if not paragraph:
            if chunks:
                pending_para_break = True
            continue
        para_flag = pending_para_break
        pending_para_break = False
        sentences = _split_sentences(paragraph)
        buf = ""
        for sentence in sentences:
            raw_pieces = [sentence]
            if len(sentence) > hard_max:
                raw_pieces = [p.strip() for p in re.split(r"(?<=,)\s+", sentence) if p.strip()]
            pieces: list[str] = []
            for raw_piece in raw_pieces:
                if len(raw_piece) <= hard_max:
                    pieces.append(raw_piece)
                else:
                    pieces.extend(_split_long_piece(raw_piece, hard_max))
            for piece in pieces:
                if buf and len(buf) + len(piece) + 1 > limit:
                    chunks.append((buf, para_flag))
                    para_flag = False
                    buf = piece
                else:
                    buf = f"{buf} {piece}".strip() if buf else piece
        if buf:
            chunks.append((buf, para_flag))
    return chunks
