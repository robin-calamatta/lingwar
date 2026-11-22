"""Download the free voice models (about 1.2 GB) used by gen2.py into scripts/voices/models."""
import os, tarfile, urllib.request, io
R = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
NEED = ["tts-models/kokoro-multi-lang-v1_0", "tts-models/vits-piper-es_ES-sharvard-medium",
        "tts-models/vits-piper-de_DE-thorsten_emotional-medium", "asr-models/sherpa-onnx-whisper-small"]
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models"); os.makedirs(D, exist_ok=True)
for n in NEED:
    name = n.split("/")[1]
    if os.path.isdir(os.path.join(D, name)): print("have", name); continue
    print("downloading", name, "…", flush=True)
    data = urllib.request.urlopen(R + n + ".tar.bz2").read()
    tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2").extractall(D)
print("done. Maltese uses Coqui TTS (pip install coqui-tts), which downloads its own model.")
