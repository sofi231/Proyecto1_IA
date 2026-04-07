from datetime import datetime
from pathlib import Path
from random import randint
from typing import Dict

from flask import Flask, jsonify, render_template, request

from .config import MODEL_OUTPUT_PATH
from .naive_bayes import MultinomialNaiveBayes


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

    def classify(self, subject: str, description: str) -> Dict:
        if self.model is None:
            self.load_model()

        text = f"{subject} {description}".strip()
        if not text:
            raise ValueError("Debes ingresar subject o description")

        predicted_class = self.model.predict(text)
        probabilities = self.model.predict_proba(text)

        ticket_id = f"TCK-{datetime.now().strftime('%Y%m%d')}-{randint(1000, 9999)}"

        return {
            "ticket_id": ticket_id,
            "subject": subject,
            "description": description,
            "predicted_class": predicted_class,
            "probabilities": probabilities,
        }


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

    return app
