"""Service d'inférence simulée"""

import re
import unicodedata

from flask import Flask, jsonify, request

app = Flask(__name__)

POSITIVE = {"aime", "bien", "content", "contente", "excellent", "genial", "heureux", "heureuse", "super"}
NEGATIVE = {"deteste", "horrible", "inquiet", "inquiete", "mal", "mauvais", "triste"}


def predict_mood(phrase: str) -> str:
    phrase = unicodedata.normalize("NFKD", phrase.lower())
    phrase = "".join(char for char in phrase if not unicodedata.combining(char))
    words = set(re.findall(r"[a-z]+", phrase))
    score = len(words & POSITIVE) - len(words & NEGATIVE)
    return "positif" if score > 0 else "negatif" if score < 0 else "neutre"


@app.post("/predict")
def predict():
    data = request.get_json(silent=True) or {}
    phrase = data.get("phrase", "")
    if not isinstance(phrase, str) or not phrase.strip():
        return jsonify(error="Une phrase est requise."), 400
    return jsonify(humeur=predict_mood(phrase))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
