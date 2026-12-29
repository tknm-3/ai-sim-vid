"""Play completed files through a virtual 390 px screen. Save small review boards from the encoded movies."""
import subprocess,os,sys,json,io
from PIL import Image
from pathlib import Path
B=Path(__file__).resolve().parent/'build'
def run(key):
    p=B/(key+'.mp4')
    pilot=key=='pilot3'
    wide=pilot or key.startswith('summit')
    print('Play',key,flush=True)
    args=['ffplay','-v','error','-threads','2','-autoexit','-vf','scale=390:-2,setpts=0.5*PTS']
    if not pilot:args+=['-af','atempo=2']
    subprocess.run(args+[str(p)],env={**os.environ,'SDL_VIDEODRIVER':'dummy','SDL_AUDIODRIVER':'dummy'},check=True,timeout=100)
    if pilot:times=[1.84,3.45,6.2,7.47,11.975,14.5]
    else:
        shots=json.loads((B/f'{key}.json').read_text())
        wanted=['hook','rule','miss','ok','fail','race','ok8','tie','joke'] if wide else (['hook','rule','miss','unload','ok'] if key.startswith('tires') else ['hook8','train','race','ok8','tie'])
        times=[s['at']+s['frames']/30*(.36 if s['key']=='hook8' else .70) for s in shots if s['key'] in wanted]
    count=2 if wide else len(times)
    w=390;h=220 if wide else 694
    board=Image.new('RGB',(count*w,((len(times)+count-1)//count)*h))
    for i,t in enumerate(times):
        sample=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',str(p),'-frames:v','1','-vf',f'scale={w}:{h}','-c:v','png','-f','image2pipe','-'])
        board.paste(Image.open(io.BytesIO(sample)),(i%count*w,i//count*h))
    board.save(B/f'{key}-qa.jpg',quality=95)
    print('OK',key,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or ['summit-ja','summit-en','tires-ja','tires-en','eight-ja','eight-en','pilot3']:run(k)
