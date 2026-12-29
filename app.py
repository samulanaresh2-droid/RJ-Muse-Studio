
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "RJ Muse Studio Voice Server is Running!"

@app.route("/generate-voice", methods=["POST"])
def generate_voice():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Please enter text"}), 400

    return jsonify({
        "message": "Server connected successfully!",
        "text": text
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
