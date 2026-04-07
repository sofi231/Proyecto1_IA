from typing import Dict, List, Sequence


def build_confusion_matrix(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    classes: Sequence[str],
) -> List[List[int]]:
    idx = {label: i for i, label in enumerate(classes)}
    matrix = [[0 for _ in classes] for _ in classes]

    for true_label, pred_label in zip(y_true, y_pred):
        if true_label not in idx or pred_label not in idx:
            continue
        matrix[idx[true_label]][idx[pred_label]] += 1

    return matrix


def _safe_div(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def compute_metrics_from_confusion(
    confusion_matrix: List[List[int]],
    classes: Sequence[str],
) -> Dict:
    per_class = {}
    total_correct = 0
    total_samples = 0
    f1_values = []

    for i, cls in enumerate(classes):
        tp = confusion_matrix[i][i]
        fp = sum(confusion_matrix[row][i] for row in range(len(classes)) if row != i)
        fn = sum(confusion_matrix[i][col] for col in range(len(classes)) if col != i)

        precision = _safe_div(tp, tp + fp)
        recall = _safe_div(tp, tp + fn)
        f1 = _safe_div(2 * precision * recall, precision + recall)

        per_class[cls] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": sum(confusion_matrix[i]),
        }
        f1_values.append(f1)

        total_correct += tp
        total_samples += sum(confusion_matrix[i])

    accuracy = _safe_div(total_correct, total_samples)
    macro_f1 = _safe_div(sum(f1_values), len(f1_values))

    return {
        "per_class": per_class,
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "confusion_matrix": confusion_matrix,
        "classes": list(classes),
    }
