import requests
from io import BytesIO
from flask import Flask, request, jsonify
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

LMNT_API_KEY = "1fdc497ee58b4172aa9a0b82a3e14054"
LMNT_ENDPOINT = "https://api.lmnt.com/v1/ai/speech/bytes"
TMPFILES_UPLOAD_URL = "https://tmpfiles.org/api/v1/upload"
MAX_CHARACTERS = 5000

LMNT_VOICES = [
    "ansel", "autumn", "bella", "brandon", "cassian", "elowen",
    "evander", "huxley", "jacob", "juniper", "kennedy", "leah",
    "lucas", "morgan", "natalie", "nyssa", "ryan", "sadie",
    "stella", "tyler", "vesper", "violet", "warrick", "zain"
]

def upload_to_tmpfiles(audio_bytes):
    try:
        files = {"file": ("audio.mp3", BytesIO(audio_bytes), "audio/mpeg")}
        response = requests.post(TMPFILES_UPLOAD_URL, files=files, timeout=60)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success" and data.get("data", {}).get("url"):
                return data["data"]["url"].replace("tmpfiles.org/", "tmpfiles.org/dl/")
        return None
    except Exception: return None

@app.route("/lmnt", methods=["GET", "POST"])
def lmnt():
    if request.method == "POST": data = request.json
    else: data = request.args
    
    voice = data.get("voice", "").strip().lower()
    text = data.get("text", "").strip()

    if not text or not voice:
        return jsonify({"success": False, "error": "Parámetros requeridos"}), 400
    if len(text) > MAX_CHARACTERS:
        return jsonify({"success": False, "error": "Excede caracteres"}), 400
    if voice not in LMNT_VOICES:
        return jsonify({"success": False, "error": "Voz no válida"}), 400

    try:
        headers = {"X-API-Key": LMNT_API_KEY, "Content-Type": "application/json"}
        payload = {"text": text, "voice": voice, "language": "auto"}
        response = requests.post(LMNT_ENDPOINT, json=payload, headers=headers, timeout=60)
        
        if response.status_code == 200:
            audio_url = upload_to_tmpfiles(response.content)
            return jsonify({"success": True, "url": audio_url})
        return jsonify({"success": False, "error": "Error API LMNT"}), 502
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))
