import os
MODELS = os.environ.get("LW_MODELS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models"))
import sherpa_onnx as so, numpy as np, glob, json
_e={}
def piper(name):
  if name not in _e:
    P=f"{MODELS}/vits-piper-{name}/";m=glob.glob(P+"*.onnx")[0]
    c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=m,tokens=P+"tokens.txt",data_dir=P+"espeak-ng-data"),num_threads=2))
    _e[name]=so.OfflineTts(c)
  return _e[name]
def speakers(name):
  P=f"{MODELS}/vits-piper-{name}/";j=json.load(open(glob.glob(P+"*.onnx.json")[0]));return j.get("speaker_id_map") or {"0":0}
from ipa import ipa
VOICE={"es":"es","de":"de","it":"it","pt":"pt-br","fr":"fr","en":"en-us"}
_tok={}
def toks(name):
  if name not in _tok:
    t=set()
    for l in open(f"{MODELS}/vits-piper-{name}/tokens.txt",encoding="utf8"):
      l=l.rstrip("\n")
      if l: t.add(l.rsplit(" ",1)[0] or " ")
    _tok[name]=t
  return _tok[name]
def say(name,text,sid=0,speed=1.0):
  ph=ipa(text,VOICE[name[:2]],kokoro=False);T=toks(name)
  g=so.GenerationConfig();g.sid=sid;g.speed=speed;g.phoneme_codepoints=[[ord(c) for c in ph if c in T]]
  a=piper(name).generate("",g);return np.asarray(a.samples,np.float32),a.sample_rate
