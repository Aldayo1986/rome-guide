"""Records every section in both languages with Kokoro, to audio/<place>/<section>.<lang>.mp3. Nothing is played.
Only re-records a section whose words or voice changed. Run with the Kokoro venv's python from the repo folder:
  ~/scout-kokoro-test/venv/bin/python tools/voice.py"""
import glob
import hashlib
import json
import os
import subprocess
import tempfile

import soundfile as sf
from kokoro_onnx import Kokoro

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~/scout-kokoro-test")
VOICES = {"en": ("af_heart", "en-us", 0.92), "es": ("ef_dora", "es", 0.82)}   # voice, language, speed (a touch slower, for a child)

kokoro = Kokoro(f"{HOME}/kokoro-v1.0.onnx", f"{HOME}/voices-v1.0.bin")
record = os.path.join(REPO, "audio", "recorded.json")
done = json.load(open(record)) if os.path.exists(record) else {}
for path in sorted(glob.glob(os.path.join(REPO, "content", "*.json"))):
    place = json.load(open(path, encoding="utf-8"))
    os.makedirs(os.path.join(REPO, "audio", place["id"]), exist_ok=True)
    for s in place["sections"]:
        for lang, (voice, code, speed) in VOICES.items():
            rel = f"audio/{place['id']}/{s['id']}.{lang}.mp3"
            text = s["title"][lang].rstrip(".!?") + ".\n" + s["text"][lang]
            said = f"{voice}|{text}" if lang == "en" else f"{voice}|{speed}|{text}"
            stamp = hashlib.sha256(said.encode()).hexdigest()
            if done.get(rel) == stamp and os.path.exists(os.path.join(REPO, rel)):
                continue
            samples, rate = kokoro.create(text, voice=voice, speed=speed, lang=code)
            with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
                sf.write(wav.name, samples, rate)
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav.name, "-ac", "1", "-b:a", "64k", os.path.join(REPO, rel)], check=True)
            done[rel] = stamp
            json.dump(done, open(record, "w"), indent=1)
            print(rel, f"{len(samples) / rate:.0f}s", flush=True)
