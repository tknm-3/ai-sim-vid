"""Play completed files through a virtual 390 px screen. Save small review boards from the encoded movies."""
import subprocess,os,sys,json,io
from PIL import Image
from pathlib import Path
B=Path(__file__).resolve().parent/'build'
def run(key):
    p=B/(key+'.mp4')
    pilot=key=='pilot2'
    wide=pilot or key.startswith('pizza')
    print('Play',key,flush=True)
    args=['ffplay','-v','error','-threads','2','-autoexit','-vf','scale=390:-2,setpts=0.5*PTS']
    if not pilot:args+=['-af','atempo=2']
    subprocess.run(args+[str(p)],env={**os.environ,'SDL_VIDEODRIVER':'dummy','SDL_AUDIODRIVER':'dummy'},check=True,timeout=100)
    if pilot:times=[1.84,3.45,6.2,7.47,11.975,14.5]
    else:
        shots=json.loads((B/f'{key}.json').read_text())
        wanted=['drop','power','no','freeze','clear','win','early2','punch'] if wide else (['drop','mini','speed','none'] if key.startswith('sprint') else ['drop','no','clear','win','early2'])
        times=[s['at']+s['frames']/30*.7 for s in shots if s['key'] in wanted]
    count=2 if wide else len(times)
    w=390;h=220 if wide else 694
    board=Image.new('RGB',(count*w,((len(times)+count-1)//count)*h))
    for i,t in enumerate(times):
        sample=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',str(p),'-frames:v','1','-vf',f'scale={w}:{h}','-c:v','png','-f','image2pipe','-'])
        board.paste(Image.open(io.BytesIO(sample)),(i%count*w,i//count*h))
    board.save(B/f'{key}-qa.jpg',quality=95)
    print('OK',key,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or ['pizza-ja','pizza-en','sprint-ja','sprint-en','rematch-ja','rematch-en','pilot2']:run(k)
