
import os
import io
import wave
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from piper_tts import PiperVoice, SynthesisConfig

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

VOICE_MODELS = {
    "telugu": "te_IN-venkatesh-medium",
    "english": "en_US-lessac-medium"
}

loaded_voice = None
loaded_language = None

def get_voice(language):
    model_name = VOICE_MODELS.get(language)

    if not model_name:
        raise ValueError("Unsupported language")

    if language not in loaded_voices:
        model_path = os.path.join(
            BASE_DIR, model_name + ".onnx"
        )

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                "Voice model not found: " + model_path
            )

        loaded_voices[language] = PiperVoice.load(model_path)

    return loaded_voices[language]


@app.route("/")
def home():
    return "RJ Muse Studio Voice Server is Running!"


@app.route("/generate-voice", methods=["POST"])
def generate_voice():
    try:
        data = request.get_json(silent=True) or {}

        text = data.get("text", "").strip()
        language = data.get("language", "english")

        speed = float(data.get("speed", 1.0))
        speed = max(0.5, min(speed, 2.0))

        if not text:
            return jsonify({"error": "Enter some text"}), 400

        voice = get_voice(language)

        config = SynthesisConfig(
            length_scale=1.0 / speed
        )

        audio_buffer = io.BytesIO()

        with wave.open(audio_buffer, "wb") as wav_file:
            voice.synthesize_wav(
                text,
                wav_file,
                syn_config=config
            )

        audio_buffer.seek(0)

        return send_file(
            audio_buffer,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="rj-muse-voice.wav"
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
