#!/usr/bin/env python3
# Minimal espeak-ng command-line stand-in (phonemes only), built on the espeak-ng library.
import sys, ctypes, espeakng_loader as E
a=sys.argv[1:]
if "--version" in a:
    print("eSpeak NG text-to-speech: 1.52.0  Data at: "+E.get_data_path()); sys.exit(0)
lib=ctypes.CDLL(E.get_library_path())
if "--voices" in a:
    import os
    print("Pty Language       Age/Gender VoiceName          File                 Other Languages")
    langs=["en-us","en","en-gb","es","fr","fr-fr","de","it","pt","pt-br","mt"]
    for l in langs: print(f" 5  {l:<15} --/M      {l}_voice          x/{l}")
    sys.exit(0)
lib.espeak_Initialize(0x02,0,E.get_data_path().encode(),0)
voice="en"; sep=ord("_"); fn=None; text=None; i=0
while i<len(a):
    x=a[i]
    if x=="-v": voice=a[i+1]; i+=1
    elif x=="-f": fn=a[i+1]; i+=1
    elif x.startswith("--ipa"): pass
    elif x in("-q",): pass
    elif x=="-b": i+=1
    elif x.startswith("--tie"): pass
    elif not x.startswith("-"): text=x
    i+=1
if fn: text=open(fn,encoding="utf8").read()
lib.espeak_SetVoiceByName(voice.encode())
lib.espeak_TextToPhonemes.restype=ctypes.c_char_p
lib.espeak_TextToPhonemes.argtypes=[ctypes.POINTER(ctypes.c_void_p),ctypes.c_int,ctypes.c_int]
buf=ctypes.create_string_buffer((text or "").encode("utf8")+b"\0")
p=ctypes.c_void_p(ctypes.addressof(buf))
out=[]
while p.value:
    r=lib.espeak_TextToPhonemes(ctypes.byref(p),1,0x02|(sep<<8))
    if r: out.append(r.decode("utf8"))
print("\n".join(" "+o for o in out))
