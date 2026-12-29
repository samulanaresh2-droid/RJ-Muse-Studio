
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
    "telugu_male": "te_IN-venkatesh-medium",
    "telugu_female": "te_IN-padmavathi-medium",
    "english_male": "en_US-lessac-medium",
    "english_female": "en_US-amy-medium"
}

loaded_voice = None
loaded_language = None

loaded_voice = None
loaded_language = None

import gc
def get_voice(language):
    global loaded_voice, loaded_language

    model_name = VOICE_MODELS.get(language)

    if not model_name:
        raise ValueError("Unsupported language")

    if loaded_language != language:

        # Release previous voice model
        loaded_voice = None
        loaded_language = None
        gc.collect()

        model_path = os.path.join(
            BASE_DIR, model_name + ".onnx"
        )

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                "Voice model not found: " + model_path
            )

        loaded_voice = PiperVoice.load(model_path)
        loaded_language = language

    return loaded_voice

@app.route("/")
def home():
    return "RJ Muse Studio Voice Server is Running!"


@app.route("/generate-voice", methods=["POST"])
def generate_voice():
    try:
        data = request.get_json(silent=True) or {}

        text = data.get("text", "").strip()
        language = data.get("language", "english")
        gender = data.get("gender", "male")

        speed = float(data.get("speed", 1.0))
        speed = max(0.5, min(speed, 2.0))

        if not text:
            return jsonify({"error": "Enter some text"}), 400

        voice_key = f"{language}_{gender}"
        voice = get_voice(voice_key)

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
