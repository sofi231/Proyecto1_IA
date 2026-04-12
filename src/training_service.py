import json
from pathlib import Path
from typing import Dict, Sequence

from .config import CLASSES
from .cross_validation import evaluate_kfold
from .data import load_dataset
from .naive_bayes import MultinomialNaiveBayes


def train_and_evaluate(
    dataset_path: str,
    model_output_path: str,
    report_output_path: str,
    text_columns: Sequence[str] = ("subject", "description"),
    label_column: str = "category",
    k: int = 5,
    alpha: float = 1.0,
    use_stopwords: bool = True,
    use_stemming: bool = True,
    seed: int = 42,
) -> Dict:
    documents, labels = load_dataset(
        csv_path=dataset_path,
        text_columns=text_columns,
        label_column=label_column,
    )

    unknown_labels = sorted({label for label in labels if label not in CLASSES})
    if unknown_labels:
        raise ValueError(
            "Se encontraron categorias no permitidas en el dataset: "
            f"{unknown_labels}. Categorias validas: {CLASSES}"
        )

    kfold_report = evaluate_kfold(
        documents=documents,
        labels=labels,
        classes=CLASSES,
        k=k,
        alpha=alpha,
        use_stopwords=use_stopwords,
        use_stemming=use_stemming,
        seed=seed,
    )

    model = MultinomialNaiveBayes(alpha=alpha, use_stopwords=use_stopwords, use_stemming=use_stemming)
    model.fit(documents, labels)
    model.save(model_output_path)

    report_path = Path(report_output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(kfold_report, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "samples": len(documents),
        "model_output_path": model_output_path,
        "report_output_path": report_output_path,
        "kfold": kfold_report,
    }
