"""Telemetry, position of every delivered box, comparison and complete media checks."""
from summit import *
from stage import OUT,BENCH,poses,at,FPS
from cut import orders,stamp,lines
import pen,traction,subprocess,wave
from PIL import Image
def experiment():
    assert load('lock.json')['signature']==signature()
    assert load('policies.json')['signature']==traction.sign()
    assert abs(max(a[4] for a in arcs)-rad(121))<1e-8
    assert len(list(csv.DictReader((D/'training.csv').open())))==26
    for k,r in OUT.items():
        m=poses(k);assert np.isfinite(m).all() and np.allclose(np.diff(m[:,0]),1/HZ)
        assert abs(m[:,3].max()-r['peak_m'])<1e-8 and abs(m[0,5])<1e-10
        assert (m[:,6]>=0).all()
        assert (m[:,9]>=0).all() and (np.diff(m[:,9])>=-1e-9).all()
        if k in ('plain','single','both'):
            check,series=simulate(r['mode'],r['lower_N'],1,record=True)
            assert check==r and np.allclose(series,m)
        if r['status']=='delivered':
            assert all(m[-1,9:12]==[1,1,0]) and r['end_s']-r['box_on_shelf_s']>=.5-1e-8
            parked=m[m[:,0]>=r['stop_s']]
            assert np.allclose(parked[:,5],0) and np.allclose(parked[:,3],H)
            assert np.allclose(parked[:,2]+C['transfer_m'],SHELF)
            assert m[m[:,0]<r['stop_s'],9].max()==0
        else:
            assert r['peak_m']<H and m[:,9:11].max()==0 and m[-1,5]<0
    for r in csv.DictReader((D/'stability.csv').open()):
        assert r['status']==OUT[{'dual':'both','plain':'plain','upper':'single'}[r['mode']]]['status']
    u=list(csv.DictReader((D/'benchmark.csv').open()))
    assert len(u)==16*25
    for tag,mn in BENCH['minimum'].items():
        rr=[r for r in u if r['policy']==tag and r['status']=='delivered']
        assert min((int(r['limit_N']) for r in rr),default=None)==mn
    assert BENCH['minimum']['fixed50']==BENCH['limit']==125
    times={r['policy']:float(r['end_s']) for r in u if int(r['limit_N'])==125 and r['status']=='delivered'}
    assert round(times['fixed50']-times['23'],1)==1.5
    for seed in traction.SEEDS:
        assert times[str(seed)]==times['fixed80']==times['fixed90']
        assert traction.train(seed)[0]==load('policies.json')['policies'][str(seed)]
    assert np.isclose(at('ai',11)[12],.7)
    assert np.allclose(poses('half')[:,12],.5)
    assert all(r['status']=='delivered' for r in csv.DictReader((D/'confirm.csv').open()))
    # Compare the actual drawn coordinates of the box and the shelf, including both aspect ratios.
    for v in [False,True]:
        for n in [1,8]:
            f=pen.Frame(v)
            found={}
            p,b=pen.platform,pen.pizza_boxes
            def mark(p,k):
                def call(f,x,y,*args,**kw):found[k]=(x,y);return p(f,x,y,*args,**kw)
                return call
            try:
                pen.platform=mark(p,'shelf');pen.pizza_boxes=mark(b,'box')
                pen.dock(f,n,0,False)
                assert found['box'][0]<found['shelf'][0]
                pen.dock(f,n,1,True)
                assert np.allclose(found['box'],found['shelf'])
                found.clear();pen.dock(f,n,0,False,empty=True,truck=False)
                assert set(found)=={'shelf'}
            finally:pen.platform=p;pen.pizza_boxes=b
    print('PASS: structure, pickup coordinates, stop, 0.5 s dwell, failures, all 400 runs and five policies',flush=True)

def video(title):
    path=str(B/(title+'.mp4'))
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    stream=probe['streams']
    v=stream[0]
    pilot=title=='pilot3'
    assert len(stream)==(1 if pilot else 2)
    wide=title.startswith('summit') or pilot
    wh=(v['width'],v['height'])
    assert wh==((1920,1080) if wide else (1080,1920))
    assert v['codec_name']=='h264' and v['avg_frame_rate']=='30/1' and v['pix_fmt']=='yuv420p'
    run=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',path]
    subprocess.run(run+['-map','0','-f','null','-'],check=True)
    stats=dict(dim=wh,frames=int(v['nb_frames']),duration=float(v['duration']),audio=None,full_decode=True)
    if pilot:
        assert stats['frames']==450
        return stats
    assert stream[1]['codec_name']=='aac' and stream[1]['sample_rate']=='48000'
    name,lang=title.split('-')
    tl=json.loads((B/f'{title}.json').read_text())
    assert [s['key'] for s in tl]==orders[name]
    assert sum(s['frames'] for s in tl)==stats['frames']
    assert abs(stats['duration']-float(stream[1]['duration']))<.0334
    assert {s['speaker'] for s in tl}=={'D','M'}
    for sub in ['ja','en']:
        captions=(B/f'{title}.{sub}.srt').read_text().strip().split('\n\n')
        assert len(captions)==len(tl)
        end=0
        for j,(entry,s) in enumerate(zip(captions,tl)):
            assert end<=s['ss']<s['ee']<=s['at']+s['frames']/FPS
            end=s['ee']
            assert entry.splitlines()==[str(j+1),stamp(s['ss'])+' --> '+stamp(s['ee']),s[sub]]
            assert lines[s['key']][1 if sub=='ja' else 2]==s[sub]
    audio=np.frombuffer(subprocess.check_output(run+['-vn','-ar','24000','-ac','1','-f','f32le','-']),'<f4')
    with wave.open(str(B/(title+'.wav')),'rb') as w:
        ref=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    assert abs(len(audio)-len(ref))<960 and len(ref)==800*stats['frames']
    cc=[]
    for p in tl:
        a=round(p['at']*24000);b=min(len(audio),a+p['frames']*800)
        x=audio[a:b]
        assert np.sqrt(np.mean(x*x))>.016
        cc.append(np.corrcoef(ref[a:b],x)[0,1])
    stats.update(audio='AAC 48k',min_shot_correlation=round(min(cc),5),peak=round(float(abs(audio).max()),4),captions=len(tl))
    assert min(cc)>.96 and stats['peak']<1
    return stats

if __name__=='__main__':
    experiment()
    if '--data' in sys.argv:sys.exit()
    stats={}
    for key in sys.argv[1:] or [f'{n}-{l}' for n in orders for l in ['ja','en']]+['pilot3']:
        stats[key]=video(key)
        print(key,stats[key],flush=True)
    if len(stats)==7:
        for lang in ['ja','en']:
            for k in ['A','B']:
                assert Image.open(B/f'tower-{lang}-{k}.png').size==(1920,1080)
        (B/'tower-checks.json').write_text(json.dumps(stats,indent=2)+'\n')
