"""Application web : python app.py  ->  http://localhost:5000"""
from flask import Flask, jsonify, request, send_from_directory

from darija import analyze
from darija.examples import get_examples

app = Flask(__name__, static_folder="static")
app.json.sort_keys = False  # garder l'ordre lexical, syntaxe, sémantique


@app.get("/")
def accueil():
    return send_from_directory("static", "index.html")


@app.post("/api/analyze")
def api_analyze():
    source = (request.get_json(silent=True) or {}).get("source", "")
    return jsonify(analyze(source))


@app.get("/api/examples")
def api_examples():
    return jsonify(get_examples())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
