import re
from typing import Iterable, List, Set

try:
    from nltk.stem.snowball import SnowballStemmer as _SnowballStemmer
    _stemmer = _SnowballStemmer("spanish")

    def _stem(token: str) -> str:
        return _stemmer.stem(token)

except ImportError:  # NLTK no instalado — stemmer de respaldo minimalista
    _SUFFIXES = (
        "aciones", "ación", "ando", "iendo", "mente", "idad", "idad",
        "ados", "idas", "idos", "adas", "mos", "nte", "do", "da",
        "ar", "er", "ir", "es", "os", "as",
    )

    def _stem(token: str) -> str:  # type: ignore[misc]
        for suffix in _SUFFIXES:
            if token.endswith(suffix) and len(token) - len(suffix) >= 4:
                return token[: len(token) - len(suffix)]
        return token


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


def stem_tokens(tokens: List[str]) -> List[str]:
    return [_stem(token) for token in tokens]


def preprocess_text(text: str, use_stopwords: bool = True, use_stemming: bool = True) -> List[str]:
    tokens = tokenize(text)
    if use_stopwords:
        tokens = remove_stopwords(tokens)
    if use_stemming:
        tokens = stem_tokens(tokens)
    return tokens
