import os
MODELS = os.environ.get("LW_MODELS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models"))
import sherpa_onnx as so, numpy as np
from ipa import ipa
M=MODELS + "/kokoro-multi-lang-v1_0/"
NAMES="af_alloy,af_aoede,af_bella,af_heart,af_jessica,af_kore,af_nicole,af_nova,af_river,af_sarah,af_sky,am_adam,am_echo,am_eric,am_fenrir,am_liam,am_michael,am_onyx,am_puck,am_santa,bf_alice,bf_emma,bf_isabella,bf_lily,bm_daniel,bm_fable,bm_george,bm_lewis,ef_dora,em_alex,ff_siwis,hf_alpha,hf_beta,hm_omega,hm_psi,if_sara,im_nicola,jf_alpha,jf_gongitsune,jf_nezumi,jf_tebukuro,jm_kumo,pf_dora,pm_alex,pm_santa,zf_xiaobei,zf_xiaoni,zf_xiaoxiao,zf_xiaoyi,zm_yunjian,zm_yunxi,zm_yunxia,zm_yunyang,em_santa".split(",")
TOK={}
for l in open(M+"tokens.txt",encoding="utf8"):
  l=l.rstrip("\n")
  if not l: continue
  sym,i=l.rsplit(" ",1); TOK[sym if sym else " "]=int(i)
_t=None
def engine():
  global _t
  if not _t:
    c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=M+"model.onnx",voices=M+"voices.bin",tokens=M+"tokens.txt",data_dir=M+"espeak-ng-data",dict_dir=M+"dict",lexicon=M+"lexicon-us-en.txt,"+M+"lexicon-zh.txt"),num_threads=2))
    _t=so.OfflineTts(c)
  return _t
def say(text,espeak_voice,speaker,speed=1.0):
  ph=ipa(text,espeak_voice)
  ids=[TOK[c] for c in ph if c in TOK]
  g=so.GenerationConfig();g.sid=NAMES.index(speaker);g.speed=speed;g.phoneme_codepoints=[[ord(c) for c in ph if c in TOK]]
  a=engine().generate("",g)
  return np.asarray(a.samples,dtype=np.float32),a.sample_rate,ph
