"""Natural-sounding voices for every word and sentence, made locally with free
open-source Coqui VITS models (no account, no API key, no cost).
Needs: Python 3.10+, Node, ffmpeg, and
    pip install "coqui-tts[codec,languages]" espeakng-loader soundfile numpy
German and English models also need an `espeak-ng` program on PATH
(the real one, or scripts/espeak-ng-shim.py copied as `espeak-ng`).
Run from the project folder:  python scripts/generate-voices.py [lang ...]"""
import json, os, re, subprocess, sys, tempfile, time
import numpy as np, soundfile as sf
os.environ.setdefault("COQUI_TOS_AGREED", "1")
from TTS.api import TTS

MODELS = {
  "es": ("tts_models/es/css10/vits", "CSS10 Spanish (VITS)"),
  "fr": ("tts_models/fr/css10/vits", "CSS10 French (VITS)"),
  "de": ("tts_models/de/thorsten/vits", "Thorsten German voice (VITS)"),
  "it": ("tts_models/it/mai_female/vits", "M-AILABS Italian female (VITS)"),
  "pt": ("tts_models/pt/cv/vits", "Common Voice Portuguese (VITS)"),
  "mt": ("tts_models/mt/cv/vits", "Common Voice Maltese (VITS)"),
  "en": ("tts_models/en/ljspeech/vits", "LJSpeech English (VITS)"),
}
ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "public", "audio")
TMP = tempfile.mkdtemp()

def normA(s): return re.sub(r"[’‘`]", "'", s)
def normS(s): return re.sub(r"\s+", " ", re.sub(r'[¿?¡!,.;:"“”]', " ", normA(s).lower())).strip()
def stripP(s): return re.sub(r'[¿?¡!,.;:"“”]', "", s).strip()
def tokens(s): return [t for t in (stripP(x) for x in re.split(r"\s+", normA(s))) if t]
def fnv(s):
  h = 2166136261; b = s.encode("utf-16-le")
  for i in range(0, len(b), 2):
    h ^= b[i] | (b[i+1] << 8); h = (h * 16777619) & 0xffffffff
  return h
def b36(n):
  d = "0123456789abcdefghijklmnopqrstuvwxyz"; o = ""
  while True:
    n, r = divmod(n, 36); o = d[r] + o
    if n == 0: return o
def key(t): return b36(fnv(normS(t)))

def clean(wav, sr):
  """Trim silence, gentle fades, even loudness, no clipping."""
  x = np.asarray(wav, dtype=np.float32)
  thr = max(1e-4, 0.02 * np.abs(x).max())
  idx = np.where(np.abs(x) > thr)[0]
  if len(idx):
    a = max(0, idx[0] - int(.03 * sr)); b = min(len(x), idx[-1] + int(.08 * sr)); x = x[a:b]
  rms = np.sqrt(np.mean(x ** 2)) + 1e-9
  x = x * min(0.1 / rms, 0.89 / (np.abs(x).max() + 1e-9))   # ~-20 dBFS RMS, peak <= -1 dBFS
  f = min(len(x) // 4, int(.012 * sr))
  if f > 0: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
  return np.concatenate([np.zeros(int(.04 * sr), np.float32), x, np.zeros(int(.12 * sr), np.float32)])

def say(tts, text, single):
  t = text.strip()
  if single and not re.search(r"[.!?]$", t): t += "."   # finished-word intonation
  return tts.tts(text=t)

C = json.loads(subprocess.check_output(["node", os.path.join(ROOT, "scripts", "extract-content.cjs")]).decode())
want = sys.argv[1:] or list(C)
for k in want:
  if k not in C or k not in MODELS: continue
  tts = TTS(MODELS[k][0], progress_bar=False)
  sr = tts.synthesizer.output_sample_rate
  items = {}
  for w in C[k]["words"]: items.setdefault(key(w), (w, True))
  for s_ in C[k]["sents"]: items.setdefault(key(s_), (s_, False))
  for s_ in C[k]["sents"]:
    for t in tokens(s_): items.setdefault(key(t), (t, True))
  os.makedirs(f"{OUT}/{k}", exist_ok=True)
  for old in os.listdir(f"{OUT}/{k}"):
    if old.endswith(".mp3"): os.remove(f"{OUT}/{k}/{old}")
  t0 = time.time()
  for i, (kk, (text, single)) in enumerate(items.items()):
    w = f"{TMP}/{k}_{kk}.wav"
    sf.write(w, clean(say(tts, text, single), sr), sr, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-ac", "1", "-ar", "44100",
                    "-c:a", "libmp3lame", "-b:a", "80k", f"{OUT}/{k}/{kk}.mp3"], check=True)
  json.dump(sorted(items), open(f"{OUT}/{k}/list.json", "w"))
  print(f"{k}: {len(items)} clips in {time.time()-t0:.0f}s", flush=True)

json.dump({"quality": "natural", "v": time.strftime("%Y%m%d%H%M")}, open(f"{OUT}/manifest.json", "w"))
json.dump({"voices": {k: {"model": m, "name": n, "source": "Coqui TTS (github.com/idiap/coqui-ai-TTS)"}
                      for k, (m, n) in MODELS.items()}}, open(f"{OUT}/sources.json", "w"), indent=1)
print("done")
