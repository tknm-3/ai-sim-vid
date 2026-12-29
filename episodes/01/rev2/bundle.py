"""Package explicitly listed private media and reproducible sources. Preserve the earlier review."""
from pathlib import Path
import sys,subprocess,zipfile,shutil,os
from gearbox import ROOT,D
B=ROOT/'build'
REPO=ROOT.parents[2]
def collect(out):
    out.mkdir(exist_ok=True,parents=True)
    names=[(B/'pilot2.mp4','pilot2.mp4'),(B/'review.json','review.json'),(D/'outcomes.json','outcomes.json'),
        (ROOT/'publishing.md','pizza-post.md'),(ROOT/'README.md','pizza-report.md')]
    for lang in ['ja','en']:
        for i in ['A','B']:
            p=B/f'cover-{lang}-{i}.png'
            names.append((p,p.name))
        for k in ['pizza','sprint','rematch']:
            for suffix in ('.mp4','.txt','.en.srt','.ja.srt','.json'):
                p=B/(k+'-'+lang+suffix)
                names.append((p,p.name))
    for src,name in names.copy():
        if src.suffix=='.mp4' and not name.startswith('pizza'):
            img=src.with_suffix('.jpg')
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss','1.2','-i',str(src),'-frames:v','1',
                '-vf','scale=720:-2','-q:v','2',str(img)],check=True)
            names.append((img,img.name))
    for src,name in names:
        dest=out/name
        if src.resolve()==dest:continue
        tmp=dest.with_suffix(dest.suffix+'.part')
        shutil.copyfile(src,tmp)
        os.replace(tmp,dest)
    old=(out/'main.mp4').is_file()
    if old:shutil.copyfile(ROOT.parent/'watch.html',out/'legacy.html')
    offline=(ROOT/'watch.html').read_text().replace('<p><a href="legacy.html">旧版のタイヤ形状実験を見る</a></p>','')
    with zipfile.ZipFile(out/'PizzaRun.zip.part','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for src,name in names:z.write(src,name)
        z.writestr('index.html',offline.replace('<a class="cta download" download href="PizzaRun.zip">日英版をまとめて保存 ↓</a>',''))
        allowed={'.py','.md','.txt','.csv','.npz','.c','.html','.json'}
        for top in [REPO/'episodes'/'01',REPO/'.agents'/'skills']:
            for src in sorted(top.rglob('*')):
                if src.is_symlink() or not src.is_file():continue
                rel=src.relative_to(REPO)
                if set(rel.parts)&{'__pycache__','build','.git','.venv','.local','logs'}:continue
                if 'data' in rel.parts and 'rev2' not in rel.parts:continue
                if top.name=='01' and 'rev2' not in rel.parts and src.name not in {'README.md','art.py','config.json','narrate.py','voice_setup.py','sim.py','search.py','requirements.txt','preview.py'}:continue
                if src.suffix in allowed or src.name=='Makefile':z.write(src,'source/'+str(rel))
    with zipfile.ZipFile(out/'PizzaRun.zip.part') as z:
        assert z.testzip() is None
        print(len(z.namelist()),'files',flush=True)
    os.replace(out/'PizzaRun.zip.part',out/'PizzaRun.zip')
    (out/'index.html.part').write_text((ROOT/'watch.html').read_text() if old else offline)
    os.replace(out/'index.html.part',out/'index.html')
if __name__=='__main__':collect(Path(sys.argv[1]).resolve())
