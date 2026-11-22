"""Text -> IPA via the espeak-ng library (same phonemizer Kokoro uses for non-English)."""
import ctypes, re, espeakng_loader as E
_lib=None
def _init():
  global _lib
  if _lib: return _lib
  _lib=ctypes.CDLL(E.get_library_path()); _lib.espeak_Initialize(0x02,0,E.get_data_path().encode(),0)
  _lib.espeak_TextToPhonemes.restype=ctypes.c_char_p
  _lib.espeak_TextToPhonemes.argtypes=[ctypes.POINTER(ctypes.c_void_p),ctypes.c_int,ctypes.c_int]
  return _lib
def ipa(text,voice,kokoro=True):
  lib=_init(); lib.espeak_SetVoiceByName(voice.encode())
  # keep punctuation: split into clauses ourselves
  out=[]
  for chunk,punct in re.findall(r"([^.,!?;:¡¿]+)([.,!?;:]*)",text):
    if not chunk.strip(): continue
    buf=ctypes.create_string_buffer(chunk.encode("utf8")+b"\0");p=ctypes.c_void_p(ctypes.addressof(buf));parts=[]
    while p.value:
      r=lib.espeak_TextToPhonemes(ctypes.byref(p),1,(0x02|0x80|(ord("^")<<8)) if kokoro else 0x02)
      if r: parts.append(r.decode("utf8"))
    out.append(" ".join(parts).strip()+(punct[:1] if punct else ""))
  s=" ".join(out)
  if not kokoro: return s
  for a,b in E2M: s=s.replace(a,b)
  return s.replace("^","").replace("\u0361","").replace("\u035c","")
E2M=sorted({"a^ɪ":"I","a^ʊ":"W","d^z":"ʣ","d^ʒ":"ʤ","e^ɪ":"A","o^ʊ":"O","ə^ʊ":"Q","s^s":"S","t^s":"ʦ","t^ʃ":"ʧ","ɔ^ɪ":"Y"}.items())
