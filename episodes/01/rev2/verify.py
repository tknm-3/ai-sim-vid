"""Verify held-out provenance, saved telemetry, exact numbers drawn, captions and decoded dubs."""
from gearbox import *
from stage import sample, states, OUT, LOCK, Frame, B, FPS
from cut import orders,stamp,lines
from movie import picture
from PIL import Image
import subprocess,sys,wave,platform

def read(name):
    with (D/name).open() as src:
        return list(csv.DictReader(src))

def experiment():
    assert LOCK['signature']==sig()
    assert L==6 and C['test_approach_m']==12 and HZ==600 and C['goal_deg']==121
    assert LOCK['counts']==[61,3721]
    assert C['free_mps']==[10,20] and C['motor_peak_W']==370
    assert C['grid_s']==.025
    for i,name in enumerate(['once','twice']):
        runs=read(['single.csv','double.csv'][i])
        assert len(runs)==LOCK['counts'][i] and len(set((p['up_s'],p['down_s']) for p in runs))==len(runs)
        assert sum(p['status']=='clear' for p in runs)==LOCK['cleared'][i]
        best=max(runs,key=lambda p:(float(p['angle_deg']),float(p['speed']) if p['status']=='clear' else 0))
        for k,v in OUT[name].items():assert (str(v)==best[k] if k=='status' else v==float(best[k])),(name,k)
    # Keep the initial upshift equal to isolate the additional downshift.
    for up,expected in [(.775,120.78),(.825,120.85)]:
        a=next(x for x in read('single.csv') if float(x['up_s'])==up)
        b=next(x for x in read('double.csv') if float(x['up_s'])==up and float(x['down_s'])==1.975)
        assert a['status']=='off' and round(float(a['angle_deg']),2)==expected and b['status']=='clear'
    assert len(read('stable.csv'))==12
    for row in read('stable.csv'):
        assert row['status']==OUT[row['name']]['status']
    for k,x in OUT.items():
        blind=k.startswith('blind_')
        assert [x['up_s'],x['down_s']]==LOCK['winners'][k.replace('blind_','')]
        a=states(k)
        assert np.isfinite(a).all() and np.allclose(np.diff(a[:,0]),1/HZ)
        assert a[0,1]==-(C['test_approach_m'] if blind else L) and a[0,5]==0
        last=round(x['time_s']*HZ)
        assert min(degrees(a[last,3]),121)==x['angle_deg']
        assert a[last,5]==x['speed'] and a[last,6]==x['contact_acc']
        assert (a[:last,6]>=0).all()
        assert (a[last,6]<0)==(x['status']=='off')
        if not blind:
            # Repeat only the development finalists. The holdout is always read from disk.
            repeat,poses=drive(*LOCK['winners'][k],record=True)
            assert repeat==x and np.allclose(poses,a,atol=1e-10,rtol=0)
    # Capture the strings actually sent to the canvas and compare with the logged records.
    captured=[]
    original=Frame.word
    def capture(frame,x,y,t,*args,**kw):
        captured.append(t)
        return original(frame,x,y,t,*args,**kw)
    Frame.word=capture
    try:
        for vertical in [False,True]:
            for en in [False,True]:
                captured.clear()
                for key in ['no','none','search','win','early2','rise','down','why']:
                    picture(key,2,3,vertical,en)
                gap=OUT['blind_twice']['time_s']-OUT['blind_once']['time_s']
                assert round(gap,2)==.11 and round(OUT['once']['angle_deg'],2)==120.85
                expect=[f"{OUT[k]['angle_deg']:.2f}°" for k in ['once','power','speed']]
                expect += [f"{OUT[k]['time_s']:.3f} s" for k in ['blind_once','blind_twice']]
                expect += [f'{gap:.2f}',f"{LOCK['counts'][1]:,}",'59.2 N','51.8 N']
                expect += [f'{degrees(sample(k,1.975)[3]):.1f}°' for k in ['twice','blind_twice']]
                expect += [f'{t:.3f} s' for t in LOCK['winners']['twice']]
                for s in expect:assert any(s in text for text in captured),s
    finally:Frame.word=original
    print('PASS: lock, grid winners, off/clear, saved poses, replay and displayed values',flush=True)

def video(title):
    path=str(B/(title+'.mp4'))
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    stream=probe['streams']
    v=stream[0]
    pilot=title=='pilot2'
    assert len(stream)==(1 if pilot else 2)
    wide=title.startswith('pizza') or pilot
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
    for key in sys.argv[1:] or [f'{n}-{l}' for n in orders for l in ['ja','en']]+['pilot2']:
        stats[key]=video(key)
        print(key,stats[key],flush=True)
    if len(stats)==7:
        for lang in ['ja','en']:
            for k in ['A','B']:
                assert Image.open(B/f'cover-{lang}-{k}.png').size==(1920,1080)
        (B/'review.json').write_text(json.dumps(stats,indent=2)+'\n')
