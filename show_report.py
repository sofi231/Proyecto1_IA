"""
Muestra el reporte de K-Fold de forma legible en la terminal.
Uso: python show_report.py [--report reports/kfold_report.json]
"""
import argparse
import json
from pathlib import Path
from statistics import stdev


def bar(value: float, width: int = 30) -> str:
    filled = round(value * width)
    return "[" + "#" * filled + "-" * (width - filled) + f"] {value*100:.2f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="reports/kfold_report.json")
    args = parser.parse_args()

    path = Path(args.report)
    if not path.exists():
        print(f"No se encontro el reporte: {path}. Ejecuta train.py primero.")
        return

    r = json.loads(path.read_text(encoding="utf-8"))

    print("=" * 60)
    print("  REPORTE DE EVALUACION K-FOLD — NAIVE BAYES")
    print("=" * 60)
    print(f"  K = {r['k']} folds")
    print(f"  Accuracy promedio : {bar(r['average_accuracy'])}")
    print(f"  Macro F1 promedio : {bar(r['average_macro_f1'])}")
    print()

    # Varianza entre folds
    accuracies = [f["accuracy"] for f in r["folds"]]
    if len(accuracies) > 1:
        std = stdev(accuracies)
        print(f"  Desv. estándar accuracy entre folds: {std*100:.4f}%")
    print()

    # Métricas por fold
    print("-" * 60)
    print("  ACCURACY POR FOLD")
    print("-" * 60)
    for fold in r["folds"]:
        print(f"  Fold {fold['fold']} ({fold['samples_test']} muestras test): "
              f"{bar(fold['accuracy'])}")

    # Métricas por clase
    print()
    print("-" * 60)
    print("  MÉTRICAS PROMEDIO POR CLASE")
    print("-" * 60)
    header = f"  {'Clase':<22} {'Precisión':>10} {'Recall':>10} {'F1':>10}"
    print(header)
    print("  " + "-" * 56)
    for cls, m in r["average_per_class"].items():
        print(f"  {cls:<22} {m['precision']:>10.4f} {m['recall']:>10.4f} {m['f1']:>10.4f}")

    # Matriz de confusión total
    print()
    print("-" * 60)
    print("  MATRIZ DE CONFUSIÓN (ACUMULADA TODOS LOS FOLDS)")
    print("-" * 60)
    classes = r["classes"]
    col_w = 18
    header_row = " " * 22 + "".join(f"{c[:16]:>{col_w}}" for c in classes)
    print(header_row)
    print("  " + "-" * (20 + col_w * len(classes)))
    for i, cls in enumerate(classes):
        row_label = f"  Real: {cls[:16]:<16}"
        row_vals = "".join(f"{r['confusion_matrix_total'][i][j]:>{col_w}}" for j in range(len(classes)))
        print(row_label + row_vals)

    print()
    print("=" * 60)
    print("  FIN DEL REPORTE")
    print("=" * 60)


if __name__ == "__main__":
    main()
