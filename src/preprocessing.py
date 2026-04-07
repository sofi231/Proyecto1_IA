import re
from typing import Iterable, List, Set

DEFAULT_STOPWORDS: Set[str] = {
    "a",
    "al",
    "algo",
    "algun",
    "alguna",
    "algunas",
    "algunos",
    "ante",
    "antes",
    "como",
    "con",
    "contra",
    "cual",
    "cuando",
    "de",
    "del",
    "desde",
    "donde",
    "dos",
    "el",
    "ella",
    "ellas",
    "ellos",
    "en",
    "entre",
    "era",
    "eramos",
    "eran",
    "es",
    "esa",
    "esas",
    "ese",
    "eso",
    "esos",
    "esta",
    "estaba",
    "estaban",
    "estado",
    "estamos",
    "estan",
    "estar",
    "este",
    "esto",
    "estos",
    "fue",
    "fueron",
    "ha",
    "hace",
    "hacia",
    "han",
    "hasta",
    "hay",
    "la",
    "las",
    "le",
    "les",
    "lo",
    "los",
    "mas",
    "me",
    "mi",
    "mis",
    "mucho",
    "muy",
    "nada",
    "ni",
    "no",
    "nos",
    "nosotros",
    "o",
    "os",
    "otra",
    "otro",
    "para",
    "pero",
    "poco",
    "por",
    "porque",
    "que",
    "quien",
    "se",
    "si",
    "sin",
    "sobre",
    "son",
    "su",
    "sus",
    "tambien",
    "te",
    "tenia",
    "tengo",
    "ti",
    "tu",
    "tus",
    "un",
    "una",
    "uno",
    "unos",
    "ya",
    "y",
}

TOKEN_PATTERN = re.compile(r"\b\w+\b", flags=re.UNICODE)


def normalize_text(text: str) -> str:
    return (text or "").strip().lower()


def tokenize(text: str) -> List[str]:
    return TOKEN_PATTERN.findall(normalize_text(text))


def remove_stopwords(tokens: Iterable[str], stopwords: Set[str] = DEFAULT_STOPWORDS) -> List[str]:
    return [token for token in tokens if token not in stopwords and len(token) > 1]


def preprocess_text(text: str, use_stopwords: bool = True) -> List[str]:
    tokens = tokenize(text)
    if use_stopwords:
        return remove_stopwords(tokens)
    return tokens
