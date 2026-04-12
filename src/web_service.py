import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from random import randint
from typing import Dict

from flask import Flask, jsonify, render_template, request

from .config import (
    DEFAULT_ALPHA,
    DEFAULT_DATASET_PATH,
    DEFAULT_K_FOLDS,
    HISTORY_PATH,
    MODEL_OUTPUT_PATH,
    REPORT_OUTPUT_PATH,
)
from .naive_bayes import MultinomialNaiveBayes
from .training_service import train_and_evaluate

# Lock para escritura concurrente al historial
_history_lock = threading.Lock()

# Lock para evitar dos reentrenamientos simultáneos
_train_lock = threading.Lock()
_training_in_progress = False


def _load_history() -> list:
    path = Path(HISTORY_PATH)
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def _append_history(entry: dict) -> None:
    with _history_lock:
        path = Path(HISTORY_PATH)
        path.parent.mkdir(parents=True, exist_ok=True)
        history = _load_history()
        history.append(entry)
        path.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


class TicketClassifierAPI:
    def __init__(self, model_path: str = MODEL_OUTPUT_PATH) -> None:
        self.model_path = model_path
        self.model = None

    def load_model(self) -> None:
        path = Path(self.model_path)
        if not path.exists():
            raise FileNotFoundError(
                f"No se encontro el modelo en {self.model_path}. Ejecuta train.py primero."
            )
        self.model = MultinomialNaiveBayes.load(self.model_path)

    def reload_model(self) -> None:
        self.model = None
        self.load_model()

    def classify(self, subject: str, description: str) -> Dict:
        if self.model is None:
            self.load_model()

        text = f"{subject} {description}".strip()
        if not text:
            raise ValueError("Debes ingresar subject o description")

        predicted_class = self.model.predict(text)
        probabilities = self.model.predict_proba(text)

        ticket_id = f"TCK-{datetime.now().strftime('%Y%m%d')}-{randint(1000, 9999)}"
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

        result = {
            "ticket_id": ticket_id,
            "timestamp": timestamp,
            "subject": subject,
            "description": description,
            "predicted_class": predicted_class,
            "probabilities": probabilities,
        }

        _append_history(result)
        return result


def create_app(model_path: str = MODEL_OUTPUT_PATH) -> Flask:
    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
        static_url_path="/static",
    )
    api = TicketClassifierAPI(model_path=model_path)

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html")

    # ── Clasificar ──────────────────────────────────────────
    @app.route("/api/classify", methods=["POST"])
    def classify_ticket():
        payload = request.get_json(silent=True) or {}
        subject = str(payload.get("subject", "")).strip()
        description = str(payload.get("description", "")).strip()

        try:
            result = api.classify(subject=subject, description=description)
            return jsonify(result), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

    # ── Historial ───────────────────────────────────────────
    @app.route("/api/history", methods=["GET"])
    def get_history():
        history = _load_history()
        return jsonify(list(reversed(history))), 200

    # ── Reporte K-Fold ──────────────────────────────────────
    @app.route("/api/report", methods=["GET"])
    def get_report():
        path = Path(REPORT_OUTPUT_PATH)
        if not path.exists():
            return jsonify({"error": "No se encontro el reporte. Ejecuta el entrenamiento primero."}), 404
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            return jsonify(report), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

    # ── Reentrenar ──────────────────────────────────────────
    @app.route("/api/retrain", methods=["POST"])
    def retrain():
        global _training_in_progress

        if _training_in_progress:
            return jsonify({"error": "Ya hay un entrenamiento en curso. Espera a que termine."}), 409

        payload = request.get_json(silent=True) or {}
        dataset_path = str(payload.get("dataset_path", DEFAULT_DATASET_PATH))
        k     = int(payload.get("k", DEFAULT_K_FOLDS))
        alpha = float(payload.get("alpha", DEFAULT_ALPHA))

        if not Path(dataset_path).exists():
            return jsonify({"error": f"No se encontro el dataset en '{dataset_path}'."}), 400

        _training_in_progress = True
        try:
            result = train_and_evaluate(
                dataset_path=dataset_path,
                model_output_path=MODEL_OUTPUT_PATH,
                report_output_path=REPORT_OUTPUT_PATH,
                k=k,
                alpha=alpha,
            )
            api.reload_model()
            return jsonify({
                "message": "Reentrenamiento completado.",
                "samples": result["samples"],
                "kfold_summary": {
                    "mean_accuracy": result["kfold"].get("mean_accuracy"),
                    "macro_f1":      result["kfold"].get("macro_f1"),
                },
            }), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500
        finally:
            _training_in_progress = False

    return app
