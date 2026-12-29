"""Shot timing, bilingual subtitles, VO performance and original mechanical effects."""
from voice import B,synth,SR,lines
from summit import D,load
import numpy as np,math,json,wave
F=30
full=list(lines)[:-2]
orders={'summit':full,
        'tires':'hook high rule onebet plain miss grip single unload ok'.split(),
        'eight':'hook8 rule share half train pick limit race over unload8 ok8 time trick tie ouch'.split()}
minimum={'hook':2.5,'hook8':2.5,'plain':3.64,'extra':3.90,'single':3.8,'unload':2.23,'unload8':2.23,
         'ok':1.45,'ok8':1.67,'race':4.4,'over':2.52,'time':3.1,'tie':2.74,'ouch':1.8,'me':1.18,'miss':2.1,'fail':2.06,'rule':2.34,
         'pick':2.65,'high':3.0,'grip':2.28,'joke':2.36}
def stamp(t):
    n=round(t*1000)
    return f'00:{n//60000:02d}:{n//1000%60:02d},{n%1000:03d}'
def effects(key,dur):
    # Dry, non-musical sound effects synthesized for this project at 24 kHz.
    n=round(SR*dur)
    x=np.arange(n)/SR
    y=np.zeros(n)
    rng=np.random.default_rng(218+sum(map(ord,key)))
    def fx(t,kind,lvl=.1):
        a=np.maximum(x-t,0)
        v=(x>t)*np.minimum(1,a*160)
        noise=rng.standard_normal(n)
        if kind=='click':
            b=(noise*.47+np.sin(a*3250)+np.sin(a*5110)*.55)*np.exp(-a*48)
        elif kind=='hit':
            b=(np.sin(2*np.pi*(126*a-105*a*a))+.17*noise)*np.exp(-a*13)
        elif kind=='bell':
            b=(np.sin(a*7212)+.45*np.sin(a*13578)+.28*np.sin(a*20671))*np.exp(-a*6)
        elif kind=='whizz':
            b=(np.convolve(noise,np.ones(15)/4,'same'))*np.exp(-np.square((a-.13)*10))
        elif kind=='fall':
            b=np.sin(2*np.pi*(679*a-416*a*a))*np.exp(-a*4)
        elif kind=='motor':
            b=(np.sin(2*np.pi*(143*a+74*a*a))+.25*np.sin(2*np.pi*(296*a+145*a*a))+.24*np.convolve(noise,np.ones(11)/4,'same'))*np.minimum(1,a*6)
        y[:]+=b*v*lvl
    if key in ('plain','extra','race','single','over'):
        fx(0,'motor',.027)
        if key!='over':fx(.01,'click',.084)
    if key in ('hook','hook8','high','grip','order','group','share','joke','rule'):
        fx(.03,'whizz',.057)
    if key in ('plain','extra'):fx(dur-1.39,'fall',.113)
    if key in ('miss','fail','order','me','joke'):fx(.02,'hit',.13)
    if key in ('grip','idle','only','limit','pick','train','idea','retort','unload','unload8'):
        fx(.08,'click',.12)
    if key in ('unload','unload8'):
        fx(.42,'hit',.063)
        fx(.795,'whizz',.055)
        fx(1.57,'click',.14)
        fx(2.074,'bell',.10)
    if key in ('ok','ok8'):fx(.02,'bell',.06)
    if key in ('hook','hook8'):fx(.11,'bell',.076)
    y[-1200:]*=np.linspace(1,0,1200)
    return y
def make(name,lang):
    tracks=[];parts=[];frames=0
    subtitles={'ja':[],'en':[]}
    script=[]
    for k in orders[name]:
        a=synth(k,lang)
        lead=.065
        if k=='me':lead=.23
        if k=='single':lead=1.02 if lang=='ja' else 1.75
        if k=='race':lead=.075 if lang=='ja' else 1.3
        if k=='plain':lead=.17
        if k=='unload8':lead=.16
        dur=max(minimum.get(k,0),lead+len(a)/SR+(.22 if k in ['stay','freeze','punch','who','me','none','early2'] else .085))
        c=math.ceil(dur*F)
        start=frames/F
        n=round(lead*SR)
        audio=effects(k,c/F)
        assert n+len(a)<len(audio),(k,dur)
        audio[n:n+len(a)]+=a
        tracks.append(audio)
        ss=start+.026
        ee=min(start+c/F-.014,start+lead+len(a)/SR+.3)
        info=dict(key=k,at=start,frames=c,ss=ss,ee=ee,speaker=lines[k][0],ja=lines[k][1],en=lines[k][2])
        parts.append(info)
        for sub in subtitles:subtitles[sub].append(f'{len(parts)}\n{stamp(ss)} --> {stamp(ee)}\n{info[sub]}\n')
        script.append(stamp(start)[:-4]+'  '+lines[k][0]+'   '+info[lang])
        frames+=c
    title=f'{name}-{lang}'
    audio=np.concatenate(tracks)
    audio*=.785/max(abs(audio))
    with wave.open(str(B/(title+'.wav')),'wb') as w:
        w.setparams((1,2,SR,len(audio),'NONE',''))
        w.writeframes(np.round(audio*32767).astype('<i2').tobytes())
    for sub in subtitles:(B/f'{title}.{sub}.srt').write_text('\n'.join(subtitles[sub]))
    (B/(title+'.txt')).write_text('\n'.join(script)+'\n')
    (B/(title+'.json')).write_text(json.dumps(parts,indent=1,ensure_ascii=False))
    print(title,len(parts),frames,round(frames/F,2))
if __name__=='__main__':
    for name in orders:
        for lang in ['ja','en']:make(name,lang)
