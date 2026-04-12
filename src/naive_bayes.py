import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence

from .preprocessing import preprocess_text


class MultinomialNaiveBayes:
    def __init__(self, alpha: float = 1.0, use_stopwords: bool = True, use_stemming: bool = True) -> None:
        self.alpha = alpha
        self.use_stopwords = use_stopwords
        self.use_stemming = use_stemming
        self.classes_: List[str] = []
        self.class_doc_counts: Dict[str, int] = {}
        self.class_total_words: Dict[str, int] = {}
        self.class_word_counts: Dict[str, Dict[str, int]] = {}
        self.class_log_prior: Dict[str, float] = {}
        self.vocabulary: List[str] = []
        self.vocab_set = set()
        self._fitted = False

    def _tokenize_documents(self, documents: Sequence[str]) -> List[List[str]]:
        return [preprocess_text(doc, use_stopwords=self.use_stopwords, use_stemming=self.use_stemming) for doc in documents]

    def _document_term_frequency(self, tokens: List[str]) -> Counter:
        return Counter(tokens)

    def fit(self, documents: Sequence[str], labels: Sequence[str]) -> None:
        if len(documents) != len(labels):
            raise ValueError("documents y labels deben tener la misma longitud")
        if not documents:
            raise ValueError("No se puede entrenar con un dataset vacio")

        tokenized_docs = self._tokenize_documents(documents)

        vocab = set()
        class_doc_counts = defaultdict(int)
        class_total_words = defaultdict(int)
        class_word_counts = defaultdict(Counter)

        for tokens, label in zip(tokenized_docs, labels):
            class_doc_counts[label] += 1
            term_freq = self._document_term_frequency(tokens)
            for token, freq in term_freq.items():
                vocab.add(token)
                class_word_counts[label][token] += freq
                class_total_words[label] += freq

        self.classes_ = sorted(class_doc_counts.keys())
        self.class_doc_counts = dict(class_doc_counts)
        self.class_total_words = dict(class_total_words)
        self.class_word_counts = {label: dict(counter) for label, counter in class_word_counts.items()}
        self.vocabulary = sorted(vocab)
        self.vocab_set = set(self.vocabulary)

        total_docs = len(documents)
        self.class_log_prior = {
            label: math.log(class_doc_counts[label] / total_docs)
            for label in self.classes_
        }
        self._fitted = True

    def _log_likelihood(self, token: str, label: str) -> float:
        if token not in self.vocab_set:
            return 0.0

        token_count = self.class_word_counts.get(label, {}).get(token, 0)
        total_words_in_class = self.class_total_words.get(label, 0)
        vocab_size = len(self.vocabulary)

        probability = (token_count + self.alpha) / (total_words_in_class + self.alpha * vocab_size)
        return math.log(probability)

    def _compute_class_log_scores(self, text: str) -> Dict[str, float]:
        if not self._fitted:
            raise RuntimeError("El modelo debe estar entrenado antes de predecir")

        tokens = preprocess_text(text, use_stopwords=self.use_stopwords, use_stemming=self.use_stemming)
        term_freq = self._document_term_frequency(tokens)

        scores = {}
        for label in self.classes_:
            score = self.class_log_prior[label]
            for token, freq in term_freq.items():
                score += freq * self._log_likelihood(token, label)
            scores[label] = score
        return scores

    def predict(self, text: str) -> str:
        scores = self._compute_class_log_scores(text)
        return max(scores, key=scores.get)

    def predict_proba(self, text: str) -> Dict[str, float]:
        scores = self._compute_class_log_scores(text)
        max_score = max(scores.values())
        exp_scores = {label: math.exp(score - max_score) for label, score in scores.items()}
        total = sum(exp_scores.values())
        return {label: value / total for label, value in exp_scores.items()}

    def save(self, output_path: str) -> None:
        if not self._fitted:
            raise RuntimeError("No se puede guardar un modelo sin entrenar")

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "alpha": self.alpha,
            "use_stopwords": self.use_stopwords,
            "use_stemming": self.use_stemming,
            "classes": self.classes_,
            "class_doc_counts": self.class_doc_counts,
            "class_total_words": self.class_total_words,
            "class_word_counts": self.class_word_counts,
            "class_log_prior": self.class_log_prior,
            "vocabulary": self.vocabulary,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, input_path: str) -> "MultinomialNaiveBayes":
        path = Path(input_path)
        if not path.exists():
            raise FileNotFoundError(f"No se encontro el modelo: {input_path}")

        payload = json.loads(path.read_text(encoding="utf-8"))

        model = cls(
            alpha=float(payload["alpha"]),
            use_stopwords=bool(payload.get("use_stopwords", True)),
            use_stemming=bool(payload.get("use_stemming", True)),
        )
        model.classes_ = list(payload["classes"])
        model.class_doc_counts = {k: int(v) for k, v in payload["class_doc_counts"].items()}
        model.class_total_words = {k: int(v) for k, v in payload["class_total_words"].items()}
        model.class_word_counts = {
            label: {token: int(freq) for token, freq in token_counts.items()}
            for label, token_counts in payload["class_word_counts"].items()
        }
        model.class_log_prior = {k: float(v) for k, v in payload["class_log_prior"].items()}
        model.vocabulary = list(payload["vocabulary"])
        model.vocab_set = set(model.vocabulary)
        model._fitted = True
        return model
