"""Package explicitly listed private media and reproducible sources. Preserve the earlier review."""
from pathlib import Path
import json,sys,subprocess,zipfile,shutil,os
from summit import ROOT,D
B=ROOT/'build'
REPO=ROOT.parents[2]
def collect(out):
    from PIL import Image
    from io import BytesIO
    from cut import orders
    cues={'summit':[('実写','hook'),('失敗','plain'),('成功','unload'),('AI対決','train')], 'tires':[('実写','hook'),('失敗','plain'),('成功','unload')], 'eight':[('実写','hook8'),('AI対決','train'),('判定','unload8')]}
    points={'pilot3':[('1枚',0),('8枚で失敗',5),('8枚で成功',10)]}
    for name in orders:
        for lang in ('ja','en'):
            title=name+'-'+lang
            shots=json.loads((B/(title+'.json')).read_text())
            points[title]=[[title2,next(a['at'] for a in shots if a['key']==key)] for title2,key in cues[name]]
    page=(ROOT/'watch.html').read_text().replace('TIMINGS',json.dumps(points,ensure_ascii=False))
    shots=json.loads((B/'summit-ja.json').read_text())
    sheet=Image.new('RGB',(1928,540),(22,32,54))
    for j,key in enumerate(['fail','ok8']):
        at=next(row['at'] for row in shots if row['key']==key)+.44
        image=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-ss',str(at),'-i',str(B/'summit-ja.mp4'),'-frames:v','1','-vf','scale=960:540','-c:v','png','-f','image2pipe','-'])
        sheet.paste(Image.open(BytesIO(image)),(968*j,0))
    sheet.save(B/'delivery.jpg',quality=96)
    out.mkdir(exist_ok=True,parents=True)
    names=[(B/'delivery.jpg','delivery.jpg'),(B/'pilot3.mp4','pilot3.mp4'),(B/'tower-checks.json','tower-checks.json'),(D/'bench.json','bench.json'),
        (D/'benchmark.csv','benchmark.csv'), (ROOT/'publishing.md','summit-post.md'),(ROOT/'README.md','summit-report.md')]
    for lang in ['ja','en']:
        for i in ['A','B']:
            p=B/f'tower-{lang}-{i}.png'
            names.append((p,p.name))
        for k in ['summit','tires','eight']:
            for suffix in ('.mp4','.txt','.en.srt','.ja.srt','.json'):
                p=B/(k+'-'+lang+suffix)
                names.append((p,p.name))
    for src,name in names.copy():
        if src.suffix=='.mp4' and not name.startswith('summit'):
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
    old=(out/'pizza-ja.mp4').is_file()
    if old:shutil.copyfile(ROOT.parent/'rev2'/'watch.html',out/'round2.html')
    offline=page.replace('<p><a href="round2.html">旧版の変速実験を見る</a></p>','')
    with zipfile.ZipFile(out/'Takabisha.zip.part','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for src,name in names:z.write(src,name,compress_type=zipfile.ZIP_STORED if src.suffix in ['.png','.jpg','.mp4'] else zipfile.ZIP_DEFLATED)
        z.writestr('index.html',offline.replace('<a class="cta download" download href="Takabisha.zip">日英版をまとめて保存 ↓</a>',''))
        allowed={'.py','.md','.txt','.csv','.npz','.c','.html','.json'}
        for top in [REPO/'episodes'/'01',REPO/'.agents'/'skills']:
            for src in sorted(top.rglob('*')):
                if src.is_symlink() or not src.is_file():continue
                rel=src.relative_to(REPO)
                if set(rel.parts)&{'__pycache__','build','.git','.venv','.local','logs'}:continue
                if ('data' in rel.parts and 'rev3' not in rel.parts) or 'rev2' in rel.parts:continue
                if top.name=='01' and 'rev3' not in rel.parts and src.name not in {'README.md','art.py','config.json','narrate.py','voice_setup.py','sim.py','search.py','requirements.txt','preview.py'}:continue
                if src.suffix in allowed or src.name=='Makefile':z.write(src,'source/'+str(rel))
    with zipfile.ZipFile(out/'Takabisha.zip.part') as z:
        assert z.testzip() is None
        print(len(z.namelist()),'files',flush=True)
    os.replace(out/'Takabisha.zip.part',out/'Takabisha.zip')
    (out/'index.html.part').write_text(page if old else offline)
    os.replace(out/'index.html.part',out/'index.html')
if __name__=='__main__':collect(Path(sys.argv[1]).resolve())
