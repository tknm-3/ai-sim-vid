"""Two original roles, two separate language mixes. No voice cloning."""
import os,sys,wave,hashlib,io,time
from pathlib import Path
from functools import lru_cache
import numpy as np
from lines import lines
from gearbox import ROOT
B=ROOT/'build'
B.mkdir(exist_ok=True)
H=ROOT.parents[2]/'.local'
SR=24000
A=B/'takes'
A.mkdir(exist_ok=True)

@lru_cache(None)
def kokoro():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.inter_op_num_threads=1
    opt.log_severity_level=3
    s=ort.InferenceSession(str(H/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider'])
    return Kokoro.from_session(s,str(H/'voices-v1.0.bin'))
@lru_cache(None)
def jp():
    sys.path.insert(0,str(ROOT.parent))
    from narrate import engine
    return engine()
def synth(k,lang):
    role,ja,en,read=lines[k]
    fiery=role=='D'
    tag=hashlib.sha256((lang+k+role+(read if lang=='ja' else en)+'v1').encode()).hexdigest()[:9]
    p=A/f'{lang}_{k}_{tag}.npy'
    if p.exists():return np.load(p)
    if lang=='ja':
        z=jp()
        style=3 if fiery else 2
        q=z.create_audio_query(read,style)
        q.speed_scale=1.145 if fiery else 1.135
        q.intonation_scale=1.17 if fiery else .98
        q.pitch_scale=-.018 if fiery else -.029
        if k in ('me','welcome','no','down'):q.speed_scale=1.025
        q.pre_phoneme_length=.04
        q.post_phoneme_length=.09
        for phrase in q.accent_phrases:
            if phrase.pause_mora:phrase.pause_mora['vowel_length']*=.69
        p.with_suffix('.txt').write_text(q.kana or '')
        with wave.open(io.BytesIO(z.synthesis(q,style)),'rb') as w:
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    else:
        x,r=kokoro().create(en,voice='am_fenrir' if fiery else 'af_heart',speed=1.065 if fiery else 1.04,lang='en-us')
        assert r==SR
    m=np.flatnonzero(abs(x)>.005)
    x=x[max(0,m[0]-1152):m[-1]+2400].astype(float)
    # Level each turn by active frames and tame isolated peaks.
    x=x*.128/max(.02,np.sqrt(np.mean(x[abs(x)>.012]**2)))
    x=.94*np.tanh(1.1*x)
    x[:120]*=np.linspace(0,1,120)
    x[-240:]*=np.linspace(1,0,240)
    np.save(p,x)
    return x
if __name__=='__main__':
    for lang in sys.argv[1:] or ['ja','en']:
        for k in lines:
            x=synth(k,lang)
            print(lang,k,round(len(x)/SR,3),flush=True)
