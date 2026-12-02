"""Backend, avec formulaire pour appeler le service d'inférence."""

import json
import os
import random
from html import escape
from urllib.error import URLError
from urllib.request import Request, urlopen

from flask import Flask, jsonify, request

app = Flask(__name__)
INFERENCE_URL = os.getenv("INFERENCE_URL", "http://inference:5001/predict")


@app.get("/")
def random_number():
    return jsonify(nombre=random.randint(0, 100))


@app.get("/version")
def version():
    return jsonify(version="v1")


@app.route("/sentiment", methods=["GET", "POST"])
def sentiment():
    result = ""
    if request.method == "POST":
        phrase = request.form.get("phrase", "").strip()
        if phrase:
            payload = json.dumps({"phrase": phrase}).encode("utf-8")
            api_request = Request(
                INFERENCE_URL,
                data=payload,
                headers={"Content-Type": "application/json"},
            )
            try:
                with urlopen(api_request, timeout=3) as response:
                    prediction = json.load(response)
                result = f"<p>Humeur détectée : <strong>{escape(prediction['humeur'])}</strong></p>"
            except (URLError, ValueError, KeyError):
                result = "<p>Le service d'inférence ne répond pas.</p>"
        else:
            result = "<p>Saisissez une phrase.</p>"

    return f"""<!doctype html>
<html lang="fr"><meta charset="utf-8"><title>TP Docker Compose</title>
<body style="font: 20px sans-serif; max-width: 700px; margin: 3rem auto">
  <h1>Détecter l'humeur d'une phrase</h1>
  <form method="post">
    <input name="phrase" aria-label="Phrase" placeholder="Je suis heureux aujourd'hui"
           style="width: 75%; padding: .5rem">
    <button type="submit" style="padding: .5rem">Analyser</button>
  </form>
  {result}
</body></html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
