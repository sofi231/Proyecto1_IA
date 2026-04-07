import csv
from pathlib import Path
from typing import List, Sequence, Tuple


def build_text_from_row(row: dict, text_columns: Sequence[str]) -> str:
    parts = [str(row.get(col, "")).strip() for col in text_columns]
    return " ".join(part for part in parts if part)


def load_dataset(
    csv_path: str,
    text_columns: Sequence[str] = ("subject", "description"),
    label_column: str = "category",
) -> Tuple[List[str], List[str]]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontro el dataset: {csv_path}")

    documents: List[str] = []
    labels: List[str] = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = set(text_columns) | {label_column}

        if not reader.fieldnames:
            raise ValueError("El CSV no contiene encabezados.")

        missing = [col for col in required_columns if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"Faltan columnas requeridas en el CSV: {missing}")

        for row in reader:
            text = build_text_from_row(row, text_columns=text_columns)
            label = str(row.get(label_column, "")).strip()
            if not text or not label:
                continue
            documents.append(text)
            labels.append(label)

    if not documents:
        raise ValueError("No hay registros validos en el dataset.")

    return documents, labels
