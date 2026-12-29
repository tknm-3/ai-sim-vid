"""Release gate: source provenance, rendered numbers, timeline, decode, sound and sync."""
from edit import *
from search import read,rank,save
from narrate import timestamp,SR
import hashlib,wave
from PIL import Image
from statistics import median

def numbers():
    check()
    with (D/'vehicles.csv').open() as src:
        cars={r['name']:r for r in csv.DictReader(src)}
    assert len(cars)==14
    for k,row in cars.items():
        for stage,field in [('step','steps'),('flat','x11')]:
            y=motion(k,stage)['states']
            assert y.shape==(C['seconds']*C['hz']+1,3,3) and np.isfinite(y).all()
            assert abs(y[-1,0,0]-float(row[field]))<1e-8
        for key in ('flat','half','quarter','steps','x0','x11','x23'):
            assert float(row[key])==vehicles[k][key]
    with (D/'trials.csv').open() as src:
        trials=list(csv.DictReader(src))
    assert len(trials)==5
    total=0
    invalid=0
    for seed,r in zip(C['seeds'],trials):
        for method in ('evo','random'):
            k=f'{method}_{seed}'
            rows=list(read(D/f'{k}.csv'))
            assert len(rows)==6400
            assert len(set(i['id'] for i in rows))==6400
            for z in rows:
                if z['score'] is None:invalid+=1;continue
                assert abs((z['x0']+z['x11']+z['x23'])/3-z['score'])<1e-9
                assert z['penetration']<=C['max_penetration_m']
            total+=len(rows)*3
            win=rank(rows[-64:] if method=='evo' else rows)[0]
            assert win==s['winners'][k]
            assert abs(win['score']-float(r[method]))<1e-9
    for k,a in s['cast'].items():
        assert abs(motion(k)['states'][-1,0,0]-a['x11'])<1e-8
    assert abs(float(cars[ev]['flat'])-median(float(r['evo']) for r in trials))<1e-8
    # Instrument the actual vector renderer and match its visible labels to source CSV.
    timeline=load(B/'main.json')
    def visible(k,u=.91,v=False):
        part=next(a for a in timeline if a['scene']==k)
        texts=[]
        original=Frame.txt
        try:
            def record(self,x,y,txt,*args,**kw):
                texts.append(str(txt))
                original(self,x,y,txt,*args,**kw)
            Frame.txt=record
            scene(part,u*part['frames']/FPS,v)
        finally:Frame.txt=original
        return '|'.join(texts)
    scores=visible('scores')
    rr=visible('roundness')
    sr=visible('stepsTable')
    for r in trials:
        assert all(num(float(r[k])) in scores for k in ('evo','random'))
        assert all(num(float(r[k])) in sr for k in ('steps','random_steps'))
        assert all(f"{float(r[k]):.3f}" in rr for k in ('c_initial_winner','c_final_winner'))
    for k in ['triangle','square','circle']:
        assert num(float(cars[k]['x11']))+' m' in visible('qualEnd',v=True)
    for k in ['circle','dodecagon']:
        assert num(float(cars[k]['steps']))+' m' in visible('stepsTable',v=True)
    for k in ['circle','dodecagon',ev]:
        assert num(float(cars[k]['flat']))+' m' in visible('reference')
    for k in ['dodecagon','evo_2903']:
        assert all(num(float(cars[k][field]))+' m' in visible('stability') for field in ['flat','half','quarter'])
    x=motion('circle','step')['states'][1125:,2,1]
    assert f'{(max(x)-x[0])*1000:.1f} mm' in visible('cause')
    assert '0.84' in visible('initial') and round(q['initial_c']['median'],2)==.84
    return dict(runs=total,invalid_candidates=invalid,label_check='pass')

def media(name):
    path=B/f'{name}.mp4'
    meta=__import__('json').loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams',str(path)]))
    v=next(x for x in meta['streams'] if x['codec_type']=='video')
    sound=[x for x in meta['streams'] if x['codec_type']=='audio']
    assert (v['width'],v['height'])==((1080,1920) if name.startswith('short') else (1920,1080))
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert v['avg_frame_rate']=='30/1'
    result=dict(video=v['codec_name'],width=v['width'],height=v['height'],frames=int(v['nb_frames']),
                seconds=float(v['duration']),audio=sound[0]['codec_name'] if sound else None,
                bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(path),'-map','0','-f','null','-'],check=True)
    result['decode']='pass'
    if name=='pilot':
        assert not sound and result['frames']==450
        return result
    assert len(sound)==1 and sound[0]['codec_name']=='aac'
    assert abs(float(sound[0]['duration'])-result['seconds'])<.04
    if name=='shortA':assert 20<=result['seconds']<=30
    if name=='shortB':assert 30<=result['seconds']<=45
    timeline=load(B/f'{name}.json')
    assert sum(a['frames'] for a in timeline)==result['frames']
    lines={'ja':[],'en':[]}
    last=0
    for a in timeline:
        for c in a['cues']:
            start,end=a['at']+c['start'],a['at']+c['end']
            assert last<=start<end<=result['seconds']+.001
            last=end
            for lang,k in [('ja','text'),('en','english')]:
                lines[lang].append(f"{len(lines[lang])+1}\n{timestamp(start)} --> {timestamp(end)}\n{c[k]}\n")
    for lang,parts in lines.items():
        assert (B/f'{name}.{lang}.srt').read_text()=='\n'.join(parts)
    result['cues_per_language']=len(lines['ja'])
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar',str(SR),'-ac','1','-f','s16le','-'])
    decoded=np.frombuffer(raw,dtype='<i2')
    with wave.open(str(B/f'{name}.wav'),'rb') as a:
        ref=np.frombuffer(a.readframes(a.getnframes()),dtype='<i2')
    assert abs(len(decoded)-len(ref))<SR*.04
    count=min(len(ref),len(decoded))
    result['peak_dBFS']=float(20*np.log10(abs(decoded.astype(float)).max()/32768))
    result['waveform_r_min']=min(float(np.corrcoef(ref[k:k+SR*4],decoded[k:k+SR*4])[0,1]) for k in [0,count//2,count-SR*4])
    assert result['waveform_r_min']>.95 and -20<result['peak_dBFS']<0
    return result

if __name__=='__main__':
    r=numbers()
    print(r,flush=True)
    for k in ('A','B'):
        with Image.open(B/f'thumbnail-{k}.png') as im:
            assert im.size==(1920,1080)
            im.verify()
    for name in ('pilot','shortA','shortB','main'):
        r[name]=media(name)
        print(name,r[name],flush=True)
    save(B/'checks.json',r)
