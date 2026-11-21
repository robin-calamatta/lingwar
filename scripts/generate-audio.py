"""Regenerate pronunciation recordings for every word and sentence.
Needs: Python 3, Node, ffmpeg, and  pip install espeakng-loader
Run from the project folder:  python scripts/generate-audio.py"""
import json, os, re, subprocess, sys, tempfile, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__))
from tts import synth
VOICE={"es":"es","fr":"fr","de":"de","it":"it","pt":"pt-br","mt":"mt","en":"en-us"}
ROOT=os.path.join(os.path.dirname(__file__),"..")
OUT=os.path.join(ROOT,"public","audio")
TMP=tempfile.mkdtemp()
def normA(s): return re.sub(r"[’‘`]","'",s)
def normS(s): return re.sub(r"\s+"," ",re.sub(r'[¿?¡!,.;:"“”]'," ",normA(s).lower())).strip()
def stripP(s): return re.sub(r'[¿?¡!,.;:"“”]',"",s).strip()
def tokens(s): return [t for t in (stripP(x) for x in re.split(r"\s+",normA(s))) if t]
def fnv(s):
  h=2166136261
  b=s.encode("utf-16-le")
  for i in range(0,len(b),2):
    c=b[i]|(b[i+1]<<8); h^=c; h=(h*16777619)&0xffffffff
  return h
def b36(n):
  d="0123456789abcdefghijklmnopqrstuvwxyz";o=""
  while True:
    n,r=divmod(n,36);o=d[r]+o
    if n==0:return o
def key(t): return b36(fnv(normS(t)))
C=json.loads(subprocess.check_output(["node",os.path.join(ROOT,"scripts","extract-content.cjs")]).decode())
jobs=[];manifest={}
for k,c in C.items():
  os.makedirs(f"{OUT}/{k}",exist_ok=True)
  items={}
  for w in c["words"]: items.setdefault(key(w),(w,125))
  for s_ in c["sents"]: items.setdefault(key(s_),(s_,140))
  for s_ in c["sents"]:
    for t in tokens(s_): items.setdefault(key(t),(t,125))
  manifest[k]=sorted(items)
  for kk,(text,rate) in items.items(): jobs.append((k,kk,text,rate))
print("files:",len(jobs))
for i,(k,kk,text,rate) in enumerate(jobs):
  synth(text,VOICE[k],os.path.join(TMP,f"{k}_{kk}.wav"),rate=rate)
def enc(j):
  k,kk,_,_=j
  subprocess.run(["ffmpeg","-v","error","-y","-i",os.path.join(TMP,f"{k}_{kk}.wav"),"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.008,loudnorm=I=-17:TP=-2:LRA=7,apad=pad_dur=0.06,aresample=22050","-ac","1","-c:a","libmp3lame","-b:a","40k",f"{OUT}/{k}/{kk}.mp3"],check=True)
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(enc,jobs))
for k,files in manifest.items():
  json.dump(files,open(f"{OUT}/{k}/list.json","w"))
print("done")
