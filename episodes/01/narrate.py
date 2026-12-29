"""A single conversational Japanese speaker. One clip per thought; score and captions follow real audio lengths."""
from pathlib import Path
from functools import lru_cache
import hashlib, math, wave, io, json
import numpy as np
from voice_setup import HOME
from search import save, ROOT
B=ROOT/'build'
A=B/'voice'
A.mkdir(exist_ok=True,parents=True)
SR=24000
@lru_cache(1)
def engine():
    from voicevox_core.blocking import Onnxruntime,OpenJtalk,Synthesizer,VoiceModelFile
    ort=Onnxruntime.load_once(filename=str(next(HOME.glob('voicevox_onnxruntime-*/lib/*.so'))))
    synth=Synthesizer(ort,OpenJtalk(str(HOME/'open_jtalk_dic_utf_8-1.11')),acceleration_mode='CPU',cpu_num_threads=1)
    with VoiceModelFile.open(HOME/'0.vvm') as model:
        assert model.metas[0].name=='四国めたん'
        synth.load_voice_model(model)
    return synth

def say(words,tone='plain'):
    key=hashlib.sha256(('metan2v3'+tone+words).encode()).hexdigest()[:16]
    p=A/(key+'.wav')
    if not p.exists():
        s=engine()
        q=s.create_audio_query(words,2)
        q.speed_scale,q.pitch_scale,q.intonation_scale={
            'plain':(1.07,-.021,1.025),'ask':(1.045,-.014,1.07),
            'live':(1.11,-.011,1.06),'slow':(1.025,-.024,1.0)}[tone]
        for phrase in q.accent_phrases:
            if phrase.pause_mora:phrase.pause_mora['vowel_length']*=.78
        q.pre_phoneme_length=.07
        q.post_phoneme_length=.13
        p.write_bytes(s.synthesis(q,2))
        p.with_suffix('.txt').write_text(q.kana or '')
    with wave.open(str(p),'rb') as f:
        assert f.getframerate()==SR and f.getnchannels()==1
        data=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float64')
    return data,p.with_suffix('.txt').read_text()

def timestamp(n):
    msec=round(n*1000)
    return f'{msec//3600000:02d}:{msec//60000%60:02d}:{msec//1000%60:02d},{msec%1000:03d}'

def create(name,scenes):
    timeline=[]
    pieces=[]
    frame=0
    allsubs={'ja':[],'en':[]}
    script=[]
    for key,options,lines in scenes:
        base=frame/30
        clips=[]
        for txt,en,read,tone in lines:
            speech,kana=say(read,tone)
            clips.append((txt,en,read,speech,kana))
        natural=sum(len(t[3]) for t in clips)/SR+0.33*len(clips)+.14
        duration=options.get('duration',max(natural,options.get('minimum',0)))
        total=round(duration*30)
        track=np.zeros(total*(SR//30))
        cues=[]
        ratio=max(1,(natural-.33*len(clips)-.14)/(duration-.18-.19*len(clips)))
        if ratio>1.075: raise ValueError((key,natural,duration,'shorten the text'))
        gap=(len(track)-sum(round(len(t[3])/ratio) for t in clips))//(len(clips)+1)
        pos=gap
        for idx,(txt,en,read,speech,kana) in enumerate(clips):
            if key=='stepRace':
                pos=round([1.06,3.82,6.32][idx]*SR)
                gap=int(.075*SR)
            if ratio>1:speech=np.interp(np.arange(round(len(speech)/ratio))*ratio,np.arange(len(speech)),speech)
            track[pos:pos+len(speech)]=speech
            start=(pos-gap*.48)/SR
            end=(pos+len(speech)+gap*.50)/SR
            cues.append(dict(start=start,end=end,text=txt,english=en,reading=read,kana=kana))
            for lang,body in [('ja',txt),('en',en)]:
                allsubs[lang].append(f'{len(allsubs[lang])+1}\n{timestamp(base+start)} --> {timestamp(base+end)}\n{body}\n')
            script.append(f'{timestamp(base+start)[:8]}　'+txt.replace('\n',''))
            pos+=len(speech)+gap
        pieces.append(track)
        timeline.append(dict(scene=key,options=options,at=base,frames=total,cues=cues))
        frame+=total
        print(name,round(base,2),key,round(total/30,2),flush=True)
    audio=np.concatenate(pieces)
    audio=audio*27000/max(1,np.max(abs(audio)))
    with wave.open(str(B/(name+'.wav')),'wb') as w:
        w.setparams((1,2,SR,len(audio),'NONE',''))
        w.writeframes(np.round(audio).astype('<i2').tobytes())
    save(B/(name+'.json'),timeline)
    for lang in allsubs:
        (B/f'{name}.{lang}.srt').write_text('\n'.join(allsubs[lang]))
    (B/f'{name}.txt').write_text('VOICEVOX:四国めたん\n\n'+'\n'.join(script)+'\n')
    print(name,'duration',frame/30)
if __name__=='__main__':
    from script import episodes
    for name,scenes in episodes().items():create(name,scenes)
