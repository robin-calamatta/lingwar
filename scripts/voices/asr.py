import os
MODELS = os.environ.get("LW_MODELS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models"))
import sherpa_onnx as so, numpy as np, re, unicodedata, difflib
W=MODELS + "/sherpa-onnx-whisper-small/small-"
_r={}
def rec(lang):
  if lang not in _r:
    _r[lang]=so.OfflineRecognizer.from_whisper(encoder=W+"encoder.int8.onnx",decoder=W+"decoder.int8.onnx",tokens=W+"tokens.txt",language=lang,task="transcribe",num_threads=2)
  return _r[lang]
def hear(samples,sr,lang):
  r=rec(lang);s=r.create_stream()
  pad=np.zeros(int(.3*sr),np.float32)
  s.accept_waveform(sr,np.concatenate([pad,samples.astype(np.float32),pad]));r.decode_stream(s);return s.result.text.strip()
def norm(t):
  t=unicodedata.normalize("NFD",t.lower());t="".join(c for c in t if unicodedata.category(c)!="Mn")
  return re.sub(r"[^a-z0-9ħġżċ ]+"," ",t.replace("'"," ").replace("-"," ")).split()
def digits(t,lang):
  try:
    from num2words import num2words
    return re.sub(r"\d+",lambda m:" "+num2words(int(m.group()),lang={"pt":"pt_BR","mt":"en"}.get(lang,lang))+" ",t)
  except Exception: return t
def score(target,heard,lang="en"):
  heard=digits(heard,lang)
  a=" ".join(norm(target));b=" ".join(norm(heard))
  if a and (" "+a+" ") in (" "+b+" "): return 1.0
  if not a: return 1.0
  return difflib.SequenceMatcher(None,a,b).ratio()
