"""Collect only intended output files. Source is limited to versioned project files."""
import json,shutil,subprocess,sys,zipfile
from pathlib import Path
from search import ROOT,D,save,load
B=ROOT/'build'
def collect(out):
    out.mkdir(exist_ok=True,parents=True)
    paths=[B/n for n in ['pilot.mp4','thumbnail-A.png','thumbnail-B.png','checks.json']]
    paths.extend([ROOT/'publishing.md',ROOT/'report.md',D/'trials.csv',D/'summary.json'])
    for k in ['main','shortA','shortB']:
        paths.extend(B/(k+suffix) for suffix in ['.mp4','.ja.srt','.en.srt','.txt'])
        save(out/f'{k}.en.json',[dict(s=a['at']+c['start'],e=a['at']+c['end'],t=c['english'])
                           for a in load(B/f'{k}.json') for c in a['cues']])
    for k in ('shortA','shortB','pilot'):
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','1','-i',str(B/f'{k}.mp4'),'-frames:v','1',
            '-vf','scale=720:-2','-q:v','2',str(out/f'{k}.jpg')],check=True)
    for p in paths:shutil.copyfile(p,out/p.name)
    shutil.copyfile(ROOT/'watch.html',out/'index.html')
    repo=ROOT.parents[1]
    with zipfile.ZipFile(out/'EP01.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in paths:z.write(p,p.name)
        if (repo/'.git').exists():
            files=subprocess.check_output(['git','ls-files','-z'],cwd=repo).decode().split('\0')
            for p in files:
                if p and (repo/p).is_file():z.write(repo/p,'source/'+p)
        else:
            for p in repo.rglob('*'):
                parts=p.relative_to(repo).parts
                if p.is_file() and not p.is_symlink() and not set(parts)&{'.venv','.local','.git','__pycache__','build'} and (p.suffix in {'.py','.c','.md','.csv','.html','.txt','.npz','.json'} or p.name=='Makefile'):
                    z.write(p,'source/'+str(p.relative_to(repo)))
    with zipfile.ZipFile(out/'EP01.zip') as z:
        assert z.testzip() is None
        print(len(z.namelist()),'files')
if __name__=='__main__':collect(Path(sys.argv[1]).resolve())
