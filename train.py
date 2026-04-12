import argparse
import json

from src.config import DEFAULT_ALPHA, DEFAULT_K_FOLDS, MODEL_OUTPUT_PATH, REPORT_OUTPUT_PATH
from src.training_service import train_and_evaluate


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Entrena Naive Bayes y evalua con K-Fold")
    parser.add_argument("--data", required=True, help="Ruta al CSV de entrenamiento")
    parser.add_argument("--model-out", default=MODEL_OUTPUT_PATH, help="Ruta de salida del modelo")
    parser.add_argument("--report-out", default=REPORT_OUTPUT_PATH, help="Ruta de salida del reporte")
    parser.add_argument("--k", type=int, default=DEFAULT_K_FOLDS, help="Numero de folds")
    parser.add_argument("--alpha", type=float, default=DEFAULT_ALPHA, help="Laplace smoothing alpha")
    parser.add_argument("--label-column", default="category", help="Nombre de la columna de categoria")
    parser.add_argument(
        "--text-columns",
        nargs="+",
        default=["subject", "description"],
        help="Columnas de texto para construir el documento",
    )
    parser.add_argument("--no-stopwords", action="store_true", help="Desactiva eliminacion de stopwords")
    parser.add_argument("--no-stemming", action="store_true", help="Desactiva stemming")
    parser.add_argument("--seed", type=int, default=42, help="Semilla para K-Fold")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    result = train_and_evaluate(
        dataset_path=args.data,
        model_output_path=args.model_out,
        report_output_path=args.report_out,
        text_columns=args.text_columns,
        label_column=args.label_column,
        k=args.k,
        alpha=args.alpha,
        use_stopwords=not args.no_stopwords,
        use_stemming=not args.no_stemming,
        seed=args.seed,
    )

    summary = {
        "samples": result["samples"],
        "model_output_path": result["model_output_path"],
        "report_output_path": result["report_output_path"],
        "average_accuracy": result["kfold"]["average_accuracy"],
        "average_macro_f1": result["kfold"]["average_macro_f1"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
