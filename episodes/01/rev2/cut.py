"""Shot timing, bilingual subtitles, VO performance and original mechanical effects."""
from voice import B,synth,SR,lines
from gearbox import D,load
import numpy as np,math,json,wave
F=30
full=list(lines)[:30]
orders={'pizza':full,
        'sprint':'drop address fuji mini power welcome speed fly none'.split(),
        'rematch':'drop twopick shift once near round no method rise down clear rematch clock race win early early2'.split()}
minimum={'drop':2.18,'power':2.77,'welcome':1.06,'speed':2.94,'fly':1.13,'down':1.1,'clear':1.5,
         'race':3.1,'near':1.03,'me':1.01,'punch':2.21,'round':1.63,'rise':3.12,'once':3.45,
         'none':2.45,'who':1.95,'win':3.1,'early':2.3,'early2':2.1,'rematch':2.6,'freeze':3.13,'stay':1.76}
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
    if key in ('power','speed','once','rise','race','down','drop'):
        fx(.04,'motor',.027);fx(.01,'click',.082)
    if key in ('drop','address','fuji','rematch','rise','back','no','punch','round','clear','none','win'):
        fx(0,'whizz',.046)
    if key in ('power','speed'):
        fx(2.4 if key=='power' else 2.56,'fall',.087)
    if key in ('welcome','fly','near'):fx(.12,'fall',.06)
    if key in ('search','shift','clock','why','stay','early','address','bet','method','mini','twopick'):
        fx(.02,'click',.087)
    if key in ('down','freeze','no','me','punch','none','round'):fx(.01,'hit',.105)
    if key in ('clear','win','drop'):fx(.05,'bell',.069)
    if key=='rise':fx(.72,'click',.10)
    if key=='down':fx(.08,'click',.12)
    if key=='race':fx(1.975,'click',.115)
    y[-1200:]*=np.linspace(1,0,1200)
    return y
def make(name,lang):
    tracks=[];parts=[];frames=0
    subtitles={'ja':[],'en':[]}
    script=[]
    for k in orders[name]:
        a=synth(k,lang)
        lead=.065
        if k=='me': lead=.26
        dur=max(minimum.get(k,0),lead+len(a)/SR+(.22 if k in ['stay','freeze','punch','who','me','none','early2'] else .085))
        c=math.ceil(dur*F)
        if k=='race':lead=.55
        if k=='near':lead=.04
        if k=='rise':lead=.06
        if k=='once':lead=.045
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
