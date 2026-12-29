"""Data-driven split screen and results of the power allocation test."""
from stage import *
import csv
with (D/'benchmark.csv').open() as src:
    records={(r['policy'],int(r['limit_N'])):r for r in csv.DictReader(src)}
def split_bar(f,x,y,w,ratio):
    f.box(x,y,w,52,AZ,11,5)
    f.rect(x+3,y+3,(w-6)*ratio,46,DRIVE,7)
    f.line(x+w*ratio,y-4,x+w*ratio,y+56,INK,6)

def train(f,t,d):
    v=f.V
    top(f,tr(f,'AIの練習  /  接地力と配分','AI PRACTICE  /  TRACTION'),tr(f,'1試行分','ONE SEED'))
    x=518 if v else 504
    y=355 if v else 403
    count=int(100000*ease(t/(d*.72)))
    f.sticker(x,y,f'{count:,}',856,173,SUN,angle=-4)
    f.word(x,y+200,tr(f,'回の配分テスト','SPLIT TESTS'),64,INK,limit=898,border=9,edge=W)
    x=521 if v else 1418
    y=984 if v else 510
    f.box(x-383,y-277,766,555,CREAM,26,8)
    f.word(x,y-200,tr(f,'空転しにくい配分を学ぶ','LEARN TO REDUCE SLIP'),51,INK,limit=695)
    for j in range(3):
        a=[250,128,54][j]
        r=load_table[a//10]*.1
        f.word(x-331,y-70+j*117,tr(f,['平地','垂直','張り出し'][j],['FLAT','VERTICAL','OVERHANG'][j]),43,INK,'l',limit=194)
        split_bar(f,x-103,y-95+j*117,408,r*ease(t*.8+j*.05))
        f.word(x+103,y-70+j*117,tr(f,f"下 {round(r*100)}％",f"{round(r*100)}% LOWER"),35,W,border=6)
load_table=load('policies.json')['policies']['23']
def board(f,k,t,d):
    v=f.V
    testing=k=='limit'
    equal=k in ['tie','ouch']
    forced=BENCH['limit']
    if testing:
        fc=max(forced,210-int(ease(t/(d*.50))*17)*5)
        head=tr(f,'力の上限を絞る','REDUCE THE LIMIT')
        meta=tr(f,'5 N ずつ','5 N STEPS')
    else:
        fc=forced
        head=tr(f,'配達完了までの時間','DELIVERY TIME')
        meta=f'{fc} N'
    top(f,head,meta)
    if testing:
        f.sticker(523 if v else 964,311 if v else 235,f'{fc} N',568,98,SUN,angle=-3)
    for j in range(2):
        x=517 if v else [507,1417][j]
        y=([603,1031] if testing else [449,893])[j] if v else (544 if testing else 462)
        w=874 if v else 805
        h=347 if v else 328
        ident=['fixed80' if equal else 'fixed50','23'][j]
        text=['AI' if j else tr(f,'下に80％固定','80% BELOW') if equal else tr(f,'半々','50 / 50')][0]
        row=records[ident,fc]
        f.box(x-w/2+7,y-h/2+9,w,h,INK,24,0)
        f.box(x-w/2,y-h/2,w,h,CREAM,22,7)
        f.rect(x-w/2+5,y-h/2+4,w-10,106,AZ if not j else 0xfff36c32,18)
        f.word(x,y-h/2+55,text,62,W,limit=w-32,border=6)
        if testing:
            ok=row['status']=='delivered'
            seal(f,x-223,y+50,64,ok)
            f.word(x+116,y+49,tr(f,'成功','CLEAR') if ok else tr(f,'失敗','FAIL'),85,INK,limit=445)
        else:
            f.word(x,y+48,(f"{float(row['end_s']):.2f} s" if equal else f"{float(row['end_s']):.1f} s"),112,INK,f=1,limit=w-42)
    if testing:
        if t>d*.52:
            badge(f,516 if v else 960,1301 if v else 810,tr(f,'120 N で両方失敗','BOTH FAIL AT 120 N'),813,98,INK,W,57)
    else:
        gap=float(records['fixed50',fc]['end_s'])-float(records['23',fc]['end_s'])
        msg=tr(f,'同着！','IT’S A TIE!') if equal else tr(f,f'AIが {gap:.1f} 秒先着',f'AI WINS BY {gap:.1f} s')
        f.sticker(532 if v else 966,1230 if v else 774,msg,814 if v else 1031,85,SUN,angle=-2)
def duel(f,t):
    v=f.V
    sec=min(11.,2.5*t)
    for j,k in enumerate(['half','ai']):
        w=1080 if v else 960
        h=611 if v else 780
        l=0 if v else w*j
        y0=151+h*j if v else 126
        r=at(k,sec)
        f.c.save()
        f.c.clipRect(sk.Rect.MakeXYWH(l,y0,w,h))
        f.c.translate(l,y0)
        if j:f.rect(0,0,w,h,0x3cffe58c)
        z=71 if v else 76
        ox=(704 if v else 651)-r[2]*z
        oy=(375 if v else 474)+r[3]*z
        structure(f,ox,oy,z,True)
        draw_car(f,r,ox,oy,z,'dual',8,1.27)
        f.box(35,40,365,292,CREAM,20,6)
        f.rect(40,43,355,80,CV if j else AZ,14)
        f.word(214,81,'AI' if j else tr(f,'半々','50 / 50'),57,W,border=6)
        f.word(212,173,tr(f,f'下 {round(r[12]*100)}％',f'{round(r[12]*100)}% LOW'),57,INK,limit=323)
        split_bar(f,64,244,306,r[12])
        badge(f,218,406,f'{r[3]:.1f} m',363,104,INK,W,61)
        f.c.restore()
    if v:f.line(0,762,1080,762,INK,11)
    else:f.line(960,123,960,909,INK,11)
    top(f,tr(f,'8枚で勝負  /  125 N','8 PIZZAS   /   125 N'),'×2.5')
def over(f,t):
    sec=min(OUT['ai']['stop_s']-.42,11+3*max(0,t-.88))
    r=at('ai',sec)
    exterior(f,'ai',sec,0 if t<.88 else 3)
    l=round(r[12]*100)
    v=f.V
    badge(f,495 if v else 768,1208 if v else 790,tr(f,f'下の車輪に {l}％',f'{l}% TO LOWER WHEELS'),737 if v else 631,114,SUN,INK,61)
def guess(f,t):
    v=f.V
    top(f,tr(f,'もっと単純に','KEEP IT SIMPLE'),'125 N')
    x=529 if v else 915
    y=828 if v else 559
    z=250 if v else 241
    f.line(0,y,f.w,y,INK,z*.16)
    f.line(0,y,f.w,y,W,z*.042)
    van(f,x,y,z,0,173*t,'dual')
    for j in range(2):
        a=80 if j else 20
        txt=tr(f,'下 80％' if j else '上 20％','LOWER 80%' if j else 'TOP 20%')
        xx=536 if v else 1512
        yy=[304,1134][j] if v else [359,711][j]
        f.sticker(xx,yy,txt,596,85,SUN if j else W,angle=-4)
        for i in range(a//20):chevron(f,x+z*1.4+45*i,y+(.34 if j else -.35)*z,0,.68,SUN)
def final(f,k,t):
    v=f.V
    top(f,tr(f,'ご注文の確認','YOUR ORDER'),'#0043')
    x=520 if v else 961;y=722 if v else 499
    sc=1.32 if v else 1
    f.trans(x,y,sc,-5 if k!='joke' else 3)
    f.box(-420,-300,854,616,INK,16,0)
    f.box(-434,-320,854,616,CREAM,16,7)
    f.word(-339,-221,'PIZZA  RUN',81,REDINK,'l',f=1)
    f.pizza(307,-205,1.52,13)
    f.line(-350,-124,337,-124,INK,5)
    f.word(-329,-11,tr(f,'ピザ','PIZZAS'),67,INK,'l')
    f.word(293,-11,'× 8',85,INK,'r',f=1)
    f.word(-329,158,tr(f,'人数','GUESTS'),66,INK,'l')
    f.word(292,148,'?' if k=='who' else '1',137,REDINK,'r',f=1)
    f.end()
    if k=='joke':f.sticker(x,y+315,tr(f,'完食できる？','GOOD LUCK!'),703,89,SUN,angle=-7)
def ai_edit(f,k,t,d):
    if k=='train':train(f,t,d)
    elif k in ['limit','time','tie','ouch']:board(f,k,t,d)
    elif k=='race':duel(f,t)
    elif k=='over':over(f,t)
    elif k=='trick':guess(f,t)
    elif k in ('who','me','joke'):final(f,k,t)
    else:raise ValueError(k)
