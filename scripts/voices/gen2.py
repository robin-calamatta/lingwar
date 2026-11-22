"""Generate two natural base voices per language ("f" bright, "m" deeper), with
several takes per clip; Whisper picks the take that most clearly says the text.
Usage: python scripts/voices/gen2.py es fr de it pt en mt   (writes public/audio/<lang>/<f|m>/<key>.mp3)
First run: pip install sherpa-onnx espeakng-loader soundfile numpy num2words "coqui-tts[codec]"  then  python scripts/voices/fetch-models.py"""
import json, os, re, subprocess, sys, time, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from asr import hear, score

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "public", "audio")
TMP = tempfile.mkdtemp()

# ---- engines -------------------------------------------------------------
def kokoro(espeak_voice, speaker):
    import kok
    def f(text, speed):
        if espeak_voice.startswith("en"):
            import sherpa_onnx as so
            a = kok.engine().generate(text, sid=kok.NAMES.index(speaker), speed=speed)
            return np.asarray(a.samples, np.float32), a.sample_rate
        a, sr, _ = kok.say(text, espeak_voice, speaker, speed)
        return a, sr
    return f

def piper_v(name, sid):
    import piper
    return lambda text, speed: piper.say(name, text, sid, speed)

_coqui = None
def coqui_mt():
    def f(text, speed):
        global _coqui
        if not _coqui:
            os.environ.setdefault("COQUI_TOS_AGREED", "1")
            from TTS.api import TTS
            _coqui = TTS("tts_models/mt/cv/vits", progress_bar=False)
        m = _coqui.synthesizer.tts_model
        m.length_scale = 1.0 / speed
        return np.asarray(_coqui.tts(text=text), np.float32), _coqui.synthesizer.output_sample_rate
    return f

VOICES = {  # lang: (whisper lang, {f: engine, m: engine})
    "es": ("es", {"f": piper_v("es_ES-sharvard-medium", 1), "m": piper_v("es_ES-sharvard-medium", 0)}),
    "fr": ("fr", {"f": kokoro("fr", "ff_siwis"), "m": kokoro("fr", "ff_siwis")}),
    "it": ("it", {"f": kokoro("it", "if_sara"), "m": kokoro("it", "im_nicola")}),
    "pt": ("pt", {"f": kokoro("pt-br", "pf_dora"), "m": kokoro("pt-br", "pm_alex")}),
    "en": ("en", {"f": kokoro("en-us", "af_heart"), "m": kokoro("en-us", "am_michael")}),
    "de": ("de", {"f": piper_v("de_DE-thorsten_emotional-medium", 0), "m": piper_v("de_DE-thorsten_emotional-medium", 4)}),
    "mt": ("mt", {"f": coqui_mt(), "m": coqui_mt()}),
}
CREDIT = {
    "es": "Sharvard Spanish voices (Piper)", "fr": "Kokoro voice Siwis", "it": "Kokoro voices Sara & Nicola",
    "pt": "Kokoro voices Dora & Alex (Brazil)", "en": "Kokoro voices Heart & Michael",
    "de": "Thorsten emotional voice (Piper)", "mt": "Common Voice Maltese (Coqui VITS)",
}

# ---- text keys (must match the app) ---------------------------------------
def normA(s): return re.sub(r"[’‘`]", "'", s)
def normS(s): return re.sub(r"\s+", " ", re.sub(r'[¿?¡!,.;:"“”]', " ", normA(s).lower())).strip()
def stripP(s): return re.sub(r'[¿?¡!,.;:"“”]', "", s).strip()
def tokens(s): return [t for t in (stripP(x) for x in re.split(r"\s+", normA(s))) if t]
def fnv(s):
    h = 2166136261; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8); h = (h * 16777619) & 0xffffffff
    return h
def b36(n):
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; o = ""
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if n == 0: return o
def key(t): return b36(fnv(normS(t)))

def clean(x, sr):
    x = np.asarray(x, np.float32)
    if not len(x): return x
    thr = max(1e-4, 0.02 * np.abs(x).max()); idx = np.where(np.abs(x) > thr)[0]
    if len(idx): x = x[max(0, idx[0] - int(.03 * sr)):min(len(x), idx[-1] + int(.08 * sr))]
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    x = x * min(0.1 / rms, 0.89 / (np.abs(x).max() + 1e-9))
    f = min(len(x) // 4, int(.012 * sr))
    if f > 0: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return np.concatenate([np.zeros(int(.03 * sr), np.float32), x, np.zeros(int(.1 * sr), np.float32)])

def second_half(a, sr):
    """From 'word. word!' keep the second word (Kokoro says a lone word poorly, but well in context).
    Cut at the quiet gap that splits the speech into two near-equal halves (both halves are the same word)."""
    fr = int(.01 * sr); n = len(a) // fr
    if n < 20: return None
    e = np.array([np.mean(a[i*fr:(i+1)*fr] ** 2) for i in range(n)]); mx = e.max()
    loud = np.where(e > .05 * mx)[0]
    if len(loud) < 10: return None
    s0, s1 = loud[0], loud[-1]
    runs = []; i = s0
    while i < s1:
        if e[i] < .01 * mx:
            j = i
            while j < s1 and e[j] < .01 * mx: j += 1
            if j - i >= 3: runs.append((i, j))
            i = j
        else: i += 1
    best = None
    for (i, j) in runs:
        left, right = i - s0, s1 - j
        if right <= 0: continue
        ratio = left / right
        if .6 <= ratio <= 1.7:
            cost = abs(1 - ratio) - .02 * (j - i)
            if best is None or cost < best[0]: best = (cost, i, j)
    if not best: return None
    _, i, j = best
    return a[max(0, j - 3) * fr:]

def takes(text, single, style):
    """Different ways to ask for the same text; Whisper chooses."""
    t = text.strip()
    if single:
        base = re.sub(r"[.!?]+$", "", t)
        first = base + ("!" if style == "f" else ".")
        return [(first, 1.0), (base + ".", 0.92), (base + "!", 1.0), (base + "...", 0.86), (base + ".", 1.06)]
    return [(t, 1.0), (t, 0.92), (t, 1.06)]

LEADIN = {"es": "Yo dije", "fr": "J'ai dit", "it": "Ho detto", "pt": "Eu disse", "en": "I said", "de": "Ich sagte", "mt": "Għedt"}
_car = {}
def carrier(k, style):
    if (k, style) not in _car:
        a, sr = VOICES[k][1][style](LEADIN[k] + ":", 1.0); _car[(k, style)] = (clean(a, sr)[:-int(.08 * sr)], sr)
    return _car[(k, style)]

C = json.loads(subprocess.check_output(["node", os.path.join(ROOT, "scripts", "extract-content.cjs")]).decode())
report = {}
for k in sys.argv[1:]:
    wl, eng = VOICES[k]
    items = {}
    for w in C[k]["words"]: items.setdefault(key(w), (w, True))
    for s_ in C[k]["sents"]: items.setdefault(key(s_), (s_, False))
    for s_ in C[k]["sents"]:
        for t in tokens(s_): items.setdefault(key(t), (t, True))
    t0 = time.time(); low = []
    for style in ("f", "m"):
        d = f"{OUT}/{k}/{style}"; os.makedirs(d, exist_ok=True)
        for kk, (text, single) in items.items():
            best = None
            for i, (tx, sp) in enumerate(takes(text, single, style)[:1] if k == "mt" else takes(text, single, style)):
                try:
                    if tx.startswith("2:"):
                        w = tx[2:]; a, sr = eng[style](w[:-1] + ". " + w, sp); a = second_half(a, sr)
                        if a is None: continue
                    else:
                        a, sr = eng[style](tx, sp)
                except Exception as e:
                    continue
                if len(a) < sr * 0.12: continue
                a = clean(a, sr)
                if k == "mt": sc = 1.0      # Whisper can't judge Maltese; the model was trained on real Maltese speakers
                elif single:   # Whisper needs context for one word: play it a lead-in ("I said:") then the clip
                    ca, csr = carrier(k, style)
                    if csr == sr: sc = score(text, hear(np.concatenate([ca, np.zeros(int(.12 * sr), np.float32), a]), sr, wl), wl)
                    else: sc = score(text, hear(a, sr, wl), wl)
                else: sc = score(text, hear(a, sr, wl), wl)
                if not best or sc > best[0]: best = (sc, a, sr)
                if sc >= 0.86: break
            if not best: print("NO AUDIO", k, style, text, flush=True); continue
            sc, a, sr = best
            if sc < 0.7: low.append((style, text, round(sc, 2)))
            w = f"{TMP}/{k}{style}{kk}.wav"; sf.write(w, a, sr, subtype="PCM_16")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-ac", "1", "-ar", "44100", "-c:a", "libmp3lame",
                            "-b:a", "64k", f"{d}/{kk}.mp3"], check=True)
            os.remove(w)
        print(f"{k}/{style}: {len(items)} clips, {time.time()-t0:.0f}s", flush=True)
    for old in os.listdir(f"{OUT}/{k}"):
        if old.endswith(".mp3"): os.remove(f"{OUT}/{k}/{old}")
    json.dump(sorted(items), open(f"{OUT}/{k}/list.json", "w"))
    report[k] = {"clips": len(items), "unclear": low}
    json.dump(report[k], open(f"{OUT}/{k}/check.json", "w"), ensure_ascii=False, indent=0)
    print(k, "unclear:", len(low), low[:12], flush=True)

# ---- tell the app which voices exist (two styles per language) and who made them
json.dump({"quality": "natural", "v": time.strftime("%Y%m%d%H%M"), "styles": ["f", "m"]}, open(f"{OUT}/manifest.json", "w"))
json.dump({"voices": {k: {"name": CREDIT[k], "source": "Kokoro / Piper via sherpa-onnx; Maltese via Coqui TTS"} for k in VOICES}},
          open(f"{OUT}/sources.json", "w"), indent=1, ensure_ascii=False)
