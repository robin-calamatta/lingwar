import ctypes, wave, array, espeakng_loader as E
lib=ctypes.CDLL(E.get_library_path())
SYNTH_CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
lib.espeak_Initialize.restype=ctypes.c_int
SR=lib.espeak_Initialize(0x02,500,E.get_data_path().encode(),0)   # AUDIO_OUTPUT_SYNCHRONOUS
_buf=array.array('h')
@SYNTH_CB
def _cb(wav,n,ev):
  if n>0: _buf.extend(ctypes.cast(wav,ctypes.POINTER(ctypes.c_short*n)).contents)
  return 0
lib.espeak_SetSynthCallback(_cb)
def synth(text,voice,path,rate=140,pitch=50):
  global _buf
  _buf=array.array('h')
  assert lib.espeak_SetVoiceByName(voice.encode())==0, voice
  lib.espeak_SetParameter(1,rate,0); lib.espeak_SetParameter(3,pitch,0)   # RATE, PITCH
  b=text.encode("utf-8")
  lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None)                        # POS_CHARACTER, CHARS_UTF8
  lib.espeak_Synchronize()
  with wave.open(path,"wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(_buf.tobytes())
  return len(_buf)/SR
if __name__=="__main__":
  for t,v in [("Il-qattus huwa żgħir.","mt"),("Fejn hi ċ-ċavetta?","mt+f3"),("Où est la clé ?","fr-fr"),("Ich möchte Hähnchen und Reis.","de")]:
    print(v,round(synth(t,v,f"/home/claude/build/audio/test_{v.replace('+','_')}.wav"),2),"s")
