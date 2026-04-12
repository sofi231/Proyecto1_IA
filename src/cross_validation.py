import random
from collections import defaultdict
from statistics import mean
from typing import Dict, List, Sequence, Tuple

from .metrics import build_confusion_matrix, compute_metrics_from_confusion
from .naive_bayes import MultinomialNaiveBayes


def stratified_kfold_indices(labels: Sequence[str], k: int, seed: int = 42) -> List[List[int]]:
    if k < 2:
        raise ValueError("k debe ser >= 2")
    if len(labels) < k:
        raise ValueError("El numero de muestras debe ser mayor o igual a k")

    grouped_indices = defaultdict(list)
    for idx, label in enumerate(labels):
        grouped_indices[label].append(idx)

    rng = random.Random(seed)
    for _, indices in grouped_indices.items():
        rng.shuffle(indices)

    folds = [[] for _ in range(k)]
    for _, indices in grouped_indices.items():
        for position, sample_index in enumerate(indices):
            folds[position % k].append(sample_index)

    for fold in folds:
        rng.shuffle(fold)

    return folds


def _split_by_indices(documents: Sequence[str], labels: Sequence[str], test_indices: List[int]) -> Tuple[List[str], List[str], List[str], List[str]]:
    test_idx_set = set(test_indices)
    x_train, y_train, x_test, y_test = [], [], [], []

    for idx, (doc, label) in enumerate(zip(documents, labels)):
        if idx in test_idx_set:
            x_test.append(doc)
            y_test.append(label)
        else:
            x_train.append(doc)
            y_train.append(label)

    return x_train, y_train, x_test, y_test


def evaluate_kfold(
    documents: Sequence[str],
    labels: Sequence[str],
    classes: Sequence[str],
    k: int = 5,
    alpha: float = 1.0,
    use_stopwords: bool = True,
    use_stemming: bool = True,
    seed: int = 42,
) -> Dict:
    folds = stratified_kfold_indices(labels, k=k, seed=seed)

    fold_reports = []
    confusion_total = [[0 for _ in classes] for _ in classes]

    for fold_id, test_indices in enumerate(folds, start=1):
        x_train, y_train, x_test, y_test = _split_by_indices(documents, labels, test_indices)

        model = MultinomialNaiveBayes(alpha=alpha, use_stopwords=use_stopwords, use_stemming=use_stemming)
        model.fit(x_train, y_train)
        y_pred = [model.predict(text) for text in x_test]

        confusion = build_confusion_matrix(y_test, y_pred, classes)
        metrics = compute_metrics_from_confusion(confusion, classes)

        for i in range(len(classes)):
            for j in range(len(classes)):
                confusion_total[i][j] += confusion[i][j]

        fold_reports.append(
            {
                "fold": fold_id,
                "samples_test": len(y_test),
                "accuracy": metrics["accuracy"],
                "macro_f1": metrics["macro_f1"],
                "per_class": metrics["per_class"],
            }
        )

    averaged_per_class = {}
    for cls in classes:
        averaged_per_class[cls] = {
            "precision": mean(report["per_class"][cls]["precision"] for report in fold_reports),
            "recall": mean(report["per_class"][cls]["recall"] for report in fold_reports),
            "f1": mean(report["per_class"][cls]["f1"] for report in fold_reports),
        }

    return {
        "k": k,
        "folds": fold_reports,
        "average_accuracy": mean(report["accuracy"] for report in fold_reports),
        "average_macro_f1": mean(report["macro_f1"] for report in fold_reports),
        "average_per_class": averaged_per_class,
        "confusion_matrix_total": confusion_total,
        "classes": list(classes),
    }
