"""Episode 1 editor. Input is a timeline and the saved pose files."""
from art import *
from search import D,load,check
import csv,sys
q=load(D/'summary.json')
s=load(D/'selection.json')
stats=q['stats']
vehicles=q['vehicles']
seed=s['representative']
ev=f'evo_{seed}'
steps=C['holdout']['steps_x_height_m']
def clamp(x):
    return min(1,max(0,x))
def ease(x):
    u=clamp(x)
    return u*u*(3-2*u)

@lru_cache(50)
def motion(k,stage='flat'):
    with np.load(D/f'motion_{stage}_{k}.npz') as z:
        return {'gene':__import__('json').loads(str(z['shape'])),'states':z['states']}
def caritem(k,label=None,stage='flat'):
    return dict(motion(k,stage),label=label or HUMAN[k])
def poses(m,t):
    return m['states'][round(min(8,max(0,t))*C['hz'])]
def tagwheel(f,x,y,r,key,tag,z=0,col=None):
    g=motion(key)['gene']
    f.wheel(x,y,r,g,z,col or (BLUE if isinstance(g,str) else ORANGE))
    f.txt(x,y+r+66,tag,52)
def cut_lines(text,v):
    if not v:return text.split('\n')
    out=[]
    for line in text.split('\n'):
        if len(line)<16:out.append(line);continue
        cut=line.find('、',4)
        cut=cut+1 if 4<cut<13 else len(line)//2
        out.extend([line[:cut],line[cut:]])
    if len(out)>2:return text.split('\n')
    return out
def num(x):return f'{x:.2f}'
def titlebar(f,title,meta,tag,u):
    f.header(title,tag,meta,u)
def step_zoom(f,t,mode,u,tag):
    v=f.V
    if mode=='hook':
        sec=min(6.23,5.19+t*.25)
        title='この段差、越えられる？'
        speed='×0.25' if sec<6.23 else '停止'
    elif mode=='detail':
        sec=5.92+t/8
        title='前輪の接点を拡大'
        speed='×0.125'
    else:
        sec=min(8,6.25+t*.25)
        title='軸はどれだけ上がった？'
        speed='×0.25' if sec<8 else '停止'
    f.header(title,tag,f'{sec:04.2f} s    {speed}',sec/8)
    m=motion('circle','step')
    a=poses(m,sec)
    cx,cy,ang=a[2]
    z=(770 if v else 530) if mode!='hook' else 385
    y0=1180 if v else 795
    ground=y0+z*.41
    left=54 if v else 60
    right=1015 if v else 1860
    xCorner=802 if v else 1325
    x0=xCorner-z*15.5
    if mode=='hook':x0+=z*max(0,13.68-cx)
    elif mode=='detail':x0+=z*max(0,15.0-cx)
    top=506 if v else 242
    f.c.save()
    f.c.clipRect(sk.Rect.MakeLTRB(left,top,right,y0+74))
    f.road(x0,ground,z,(left,top,right,y0+74),steps,False)
    for pos in [14,14.5,15,16.5]:
        h=ground-z*(.41 if pos<15.5 else .75)
        aX=x0+pos*z
        if left+46<aX<right-48:f.txt(aX,h+38,f'{pos:g}m',32,GREY,f=1)
    f.car(a,x0,ground,z,'circle',BLUE)
    x=x0+z*15.5
    y=ground-.75*z
    if x<right-205:
        f.line(x+137,y,x+137,y0,RUST,5)
        for h in (y,y0):f.line(x+114,h,x+158,h,RUST,5)
        f.rect(x+20,(y+y0)/2-32,178,64,0xffd9e0df,5)
        f.txt(x+106,(y+y0)/2,'34 cm',40,RUST,'c',1)
        if sec>=6.24:
            f.circle(x,y,23+5*sin(7*t),RUST,6)
            f.circle(x,y,9,YELLOW)
    f.c.restore()
    dx=round((np.max(m['states'][1125:,2,1])-m['states'][1125,2,1])*1000,1)
    if v:
        f.txt(530,406,'真円   /   直径 80 cm',57,INK)
        f.txt(520,1362,f'軸の上昇は最大 約 {dx} mm' if mode=='cause' else '初見コース    /    3段目',53,RUST,limit=940)
    else:
        f.txt(80,198,'真円    /    直径 80 cm' if mode!='hook' else '初見コース   /   3段目',42,GREY,'l')
        if mode=='cause':f.txt(1840,198,f'接触直前から最大 約 {dx} mm 上昇',43,RUST,'r')
        elif mode=='detail':f.txt(1840,198,'接点に注目',43,RUST,'r')

def step_overview(f,t,u):
    v=f.V
    f.header('平地の1位、段差へ。','06','初見   /   37°',u)
    if v:
        tagwheel(f,535,662,238,'circle','真円  ・  平地 24.29 m',-.55*t)
        z=270
        base=1377
        left=74
        w=299
    else:
        tagwheel(f,369,467,217,'circle','真円  ・  平地 24.29 m',-.55*t)
        z=463
        base=805
        left=725
        w=366
    for i,cm in enumerate([16,25,34]):
        top=base-z*steps[i][1]
        f.rect(left+i*w,top,w,base-top+14,INK)
        f.rect(left+i*w,top,w,9,ORANGE)
        f.txt(left+(i+.5)*w,top-63,str(cm)+' cm',58,RUST if i==2 else INK,f=1)
    f.txt(left+1.5*w,base+58,'段差の高さ   /   模式図',34,GREY)
def step_solo(f,t,u):
    m=motion('circle','step')
    a=poses(m,t)
    d=a[0,0]
    f.header('真円はどこまで行く？','06',f'{t:04.2f} s   ×1',t/8)
    f.txt(515,440,f'{d:.2f} m',105,INK,f=1)
    z=292
    anchor=438-z*d
    y=1003+z*(a[0,1]-.69)
    f.c.save()
    f.c.clipRect(sk.Rect.MakeLTRB(38,562,1012,1105))
    f.road(anchor,y,z,(38,562,1012,1105),steps)
    f.car(a,anchor,y,z,'circle',BLUE)
    f.c.restore()
    for j,(xx,h) in enumerate(steps):
        x=203+j*307
        col=BLUE if d>xx+.8 else INK
        if j==2 and d>14:col=RUST
        f.rect(x-141,1190,282,192,col,19)
        f.txt(x,1241,f'{j+1}段目',40,WHITE)
        f.txt(x,1322,f'{[16,25,34][j]} cm',55,WHITE,f=1)
def step_result(f,t,u):
    v=f.V
    f.header('段差での8秒間','06','37°  /  1走ずつ',u)
    if v:
        rows=[('真円',vehicles['circle']['steps'],BLUE),('正十二角形',vehicles['dodecagon']['steps'],BLUE),
              ('進化の中央値',stats['steps']['median'],ORANGE)]
        for j,(name,val,col) in enumerate(rows):
            y=455+305*j
            f.txt(84,y,name,57,INK,'l')
            f.txt(968,y,f'{val:.2f} m',62,INK,'r',1)
            f.rect(86,y+89,868,53,LIN)
            f.rect(86,y+89,868*val/15*ease(t/1.2),53,col)
        f.txt(524,1365,'進化5台   12.43 ～ 13.81 m',48,GREY)
    else:
        from panels import table
        table(f,['試行','進化案','ランダム'],[[str(i['trial']),num(i['steps']),num(i['random_steps'])] for i in q['trials']],
              [num(stats[k]['median']) for k in ['steps','random_steps']],left=60,w=958)
        for j,(k,lab) in enumerate([('circle','真円'),('dodecagon','正十二角形')]):
            y=310+220*j
            f.wheel(1186,y,85,k,0,BLUE)
            f.txt(1314,y-43,lab,51,INK,'l')
            f.txt(1314,y+41,num(vehicles[k]['steps'])+' m',69,NAVY,'l',1)
        f.txt(1460,742,'進化案の範囲',44,GREY)
        f.txt(1460,810,'12.43 – 13.81 m',56,RUST,f=1)

def scene(a,t,v):
    key=a['scene']
    u=t/(a['frames']/FPS)
    cue=max(0,sum(t>=x['start'] for x in a['cues'])-1)
    cap=cut_lines(a['cues'][cue]['text'],v)
    f=Frame(v)
    if key in ['qualStart','qualRace','qualEnd']:
        items=[caritem(k) for k in ('triangle','square','circle')]
        sec={'qualStart':0,'qualRace':t,'qualEnd':8}[key]
        text={'qualStart':'どの形が勝つ？','qualRace':'同じモーターで8秒','qualEnd':'真円がいちばん遠くへ'}[key]
        pace='×1' if key=='qualRace' else ('結果' if sec==8 else '待機')
        if not v:text+='   /   11°・各車を追跡'
        race(f,items,sec,text,'01',cap,pace,credit=v and key=='qualEnd',follow=True)
        return f
    if key=='stepStart':step_overview(f,t,u)
    elif key=='stepRace':
        if v:step_solo(f,t,u)
        else:
            items=[caritem('circle',stage='step'),caritem('dodecagon',stage='step'),caritem(ev,'100世代','step')]
            race(f,items,t,'初見の3段   /   初期角 37°','06',cap,steps=steps)
            return f
    elif key=='stepsTable':step_result(f,t,u)
    elif key=='hook' and cue==1:
        sec=min(7.9,6.86+.5*(t-a['cues'][1]['start']))
        race(f,[caritem('dodecagon'),caritem('evo_2903','100世代')],sec,'正十二角形 vs 進化案  /  試行2','01',cap,'×0.5' if sec<7.9 else '停止')
        return f
    elif key in ('hook','detail','cause'):step_zoom(f,t,key,u,'01' if key=='hook' else '06')
    else:
        from panels import panel
        panel(f,key,t,u,cue,cap)
    f.footer(cap,credit=key=='stepsTable')
    return f

def edit(name,still=False):
    timeline=load(B/(name+'.json'))
    v=name!='main'
    def draw(t):
        a=next(a for a in reversed(timeline) if a['at']<=t+.000001)
        return scene(a,t-a['at'],v)
    if still:
        for j,a in enumerate(timeline):
            for k,part in enumerate((.16,.81)):
                im=scene(a,part*a['frames']/FPS,v)
                im.save(B/f'{name}-{j:02d}-{k}.png')
        return
    dur=sum(a['frames'] for a in timeline)/FPS
    print(name,round(dur,3),flush=True)
    encode(B/(name+'.mp4'),dur,draw,v,B/(name+'.wav'))
if __name__=='__main__':
    check()
    for n in [k for k in sys.argv[1:] if k!='--still'] or ['main','shortA','shortB']:
        edit(n,'--still' in sys.argv)
