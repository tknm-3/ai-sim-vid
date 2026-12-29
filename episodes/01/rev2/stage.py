"""Coaster, race camera, scoreboard, and twin-screen replay from stored states."""
from ink import *
from lines import lines
from functools import lru_cache
OUT=load('outcomes.json')
LOCK=load('lock.json')
@lru_cache(12)
def states(k):
    with np.load(D/(k+'.npz')) as z:return z['states']
def sample(k,t):return states(k)[min(len(states(k))-1,max(0,round(t*HZ)))]
def tr(f,j,e):return e if f.en else j
def color(k):return AZ if k.replace('blind_','') in ['speed','once'] else OR
def angle(a):return min(121,degrees(a))
def label(f,k):
    return {'power':tr(f,'一速固定','FIRST GEAR'),'speed':tr(f,'二速固定','SECOND GEAR'),
        'once':tr(f,'変速 1回','1 SHIFT'),'twice':tr(f,'変速 2回','2 SHIFTS')}[k.replace('blind_','')]
def route(a):
    return R*sin(a),R*(1-cos(a))
def track(f,x,y,z,extent,stamp=True):
    start=x-min(extent*z+2*z,x+1250)
    P=[(start,y),(x,y)]+[(x+z*px,y-z*py) for px,py in (route(i*GOAL/85) for i in range(1,86))]
    # Lattice supports and a double rail.
    for i in range(1,10):
        a=GOAL*(10-i)/10
        xx=x+(R+.22)*sin(a)*z
        yy=y-z*(R-(R+.22)*cos(a))
        if xx>f.w+500 or xx<-500:continue
        if i in [2,5]:
            f.line(xx,yy,xx+2.34*z,yy+2.06*z,0xff37517b,z*.135)
            f.line(xx+2.34*z,yy+2.06*z,xx+2.34*z,y+1.5*z,0xff37517b,z*.135)
            f.line(xx+.125*z,yy,xx+2.34*z,yy+2.03*z,0xff6487a1,z*.04)
    for j in range(14):
        xx=x-j*1.76*z
        if xx<start:break
        f.line(xx,y,xx,y+4*z,0xff385379,.125*z)
        f.line(xx,y,xx+1.75*z,y+2.18*z,0xff385379,.105*z)
    f.poly(P,INK,z*.36,False)
    f.poly(P,0xfff25139,z*.24,False)
    for j in range(1,20):
        a=GOAL*j/20
        xx,yy=route(a)
        px=x+xx*z;py=y-yy*z
        f.line(px,py,px+sin(a)*z*.29,py+cos(a)*z*.29,INK,z*.065)
    f.poly(P,INK,z*.16,False)
    f.poly(P,PAPER,z*.071,False)
    # Marks on the inside of the arc show real angular progress.
    for deg in range(0,121,10):
        a=radians(deg)
        px,py=route(a)
        ox=x+px*z;oy=y-py*z
        f.line(ox-.1*z*sin(a),oy-.1*z*cos(a),ox-.26*z*sin(a),oy-.26*z*cos(a),INK,4)
    for j in range(1,extent+1):
        xx=x-j*z
        f.rect(xx-2,y-19,4,21,INK)
    if stamp:
        for deg in [90]:
            xx=x+z*R; yy=y-z*R
            if xx-80<f.w:f.word(xx+.32*z,yy,'90°',min(47,z*.37),INK,'l',f=1,border=7,edge=W)
    a,b=route(GOAL)
    xx=x+a*z; yy=y-b*z
    f.trans(xx,yy,min(1.24,z/96))
    f.line(0,0,0,-98,INK,9)
    for i in range(5):
        for j in range(3):f.rect(i*17,-98+j*17,17,17,INK if (i+j)%2 else W)
    f.rect(-1,-99,87,53,INK,1,3)
    f.disk(0,0,13,SUN,5)
    f.end()

def path_progress(f,x,y,z,r):
    a=max(0,r[3])
    if a>.03:
        f.poly([(x+(R-.025)*z*sin(u),y-z*(R-(R-.025)*cos(u))) for u in np.linspace(0,a,55)],SUN,6,False)
def dotcar(f,k,t,x,y,z):
    r=sample(k,t)
    _,px,py,a,speedpos,spd,n,g,acc,on=r
    ang=degrees(a)
    if not on:
        dt=t-OUT[k]['time_s']
        ang+=degrees(spd/R*dt)
    posx=x+px*z-.11*z*sin(a)
    posy=y-py*z-.11*z*cos(a)
    if not on:
        for j in range(1,14):
            old=sample(k,t-j*.065)
            if old[-1]:break
            f.circle(x+old[1]*z-.11*z*sin(a),y-old[2]*z-.11*z*cos(a),max(2,10-j*.55),W)
    f.van(posx,posy,z*2.23,ang,degrees(speedpos/.302),color(k),flight=not on,t=t,stationary=spd<.2)
    return r

def small_top(f,title,meta='',shade=SUN):
    w=f.w
    h=106 if f.V else 90
    f.streak(27,26,w*(.6 if f.V else .42),h,INK)
    f.word(78,24+h/2,title,57 if f.V else 50,shade,'l',w*(.6 if f.V else .42)-98)
    if meta:
        ww=355 if f.V else 370
        f.box(w-ww-44 if f.V else 855,29,ww,h-6,PAPER,10,5)
        f.word(w-ww/2-44 if f.V else 855+ww/2,26+h/2,meta,40,INK,limit=ww-30)

def HUD(f,k,r,end=False,goal=False,win=False,close=False):
    v=f.V
    st=OUT[k]
    x=216 if v else 264
    y=253 if v else 275
    sc=.78 if v else 1
    f.trans(x,y,sc)
    f.box(-184,-105,379,226,INK,22,0)
    f.box(-190,-114,379,226,W,22,7)
    f.rect(-183,-106,365,63,color(k),12)
    f.word(-3,-75,label(f,k),45,WHITE,limit=330,border=3)
    val=st['angle_deg'] if end else angle(r[3])
    num=f'{val:.2f}°' if (end or val>120) and val<121 else f'{val:.1f}°'
    f.word(-2,29,num,87,INK,limit=342,f=1)
    f.end()
    if v:
        x=748; y=242
    else:y=471
    f.trans(x,y,sc)
    f.box(-176,-55,352,111,INK,12,0)
    f.disk(-119,0,37,SUN,0)
    f.word(-119,0,str(int(r[7])),49,f=1)
    f.word(46,-3,f'{r[5]:.2f} m/s' if r[-1] else tr(f,'離脱','OFF'),49,W,limit=226,f=None)
    f.end()
    if goal:
        f.sticker(f.w*.42 if not v else 524,434 if v else 255,'121°',265,75)
    if end:
        txt=tr(f,'配達完了！','DELIVERED!') if win else tr(f,'レール離脱','OFF TRACK')
        f.sticker(286 if v else 654,(1204 if not (win or close) else 484) if v else 592,txt,431 if v else 486,72 if v else 62,SEA if win else SUN,angle=-7)

def race(f,k,t,rate=1,title=None,style='normal',result=True):
    v=f.V
    tm=OUT[k]['time_s']
    stop=tm if OUT[k]['status']=='clear' else tm+1.08
    t=max(0,min(t,stop))
    r=sample(k,t)
    dist=int(C['test_approach_m'] if k.startswith('blind') else L)
    if style=='hook':
        z=179 if v else 158
        x=f.w*(.56 if v else .69)-r[1]*z
        y=(840 if v else 430)+r[2]*z
    elif style=='close':
        z=239 if v else 194
        x=f.w*(.5 if v else .68)-r[1]*z
        y=(853 if v else 436)+r[2]*z
    else:
        z=150 if v else 102
        x=(427 if v else 1110)-z*min(0,r[1])*(.87 if v else .15)
        if v:x-=206*ease(r[3]/1.5)
        y=(1240+min(176,r[2]*33)) if v else 867
    track(f,x,y,z,dist)
    path_progress(f,x,y,z,r)
    dotcar(f,k,t,x,y,z)
    stopped=rate==0 or t>=stop-.001
    badge=tr(f,'停止','HOLD') if stopped else f'×{rate:g}'
    small_top(f,title or tr(f,'121°  ピザ配達','121°  PIZZA RUN'),f'{r[0]:.2f} s   {badge}')
    if style=='hook':
        f.sticker(483 if v else 466,281 if v else 278,'121°',615,161,SUN,angle=-7)
        f.sticker(531 if v else 498,460 if v else 476,tr(f,'逆走で届けろ！','DELIVER UPHILL!'),655,71,PAPER,angle=-4)
    else:
        end=t>=tm-.0001 and result
        HUD(f,k,r,end,False,OUT[k]['status']=='clear',style=='close')

def split(f,t,early=False,out=False):
    v=f.V
    parts=['twice','blind_twice'] if early else ['blind_once','blind_twice']
    for j,k in enumerate(parts):
        w=1080 if v else 960
        h=595 if v else 785
        l=0 if v else j*w
        top=145+j*h if v else 130
        f.c.save()
        f.c.clipRect(sk.Rect.MakeXYWH(l,top,w,h))
        f.c.translate(l,top)
        if j:f.rect(0,0,w,h,0x2affee85)
        tm=OUT[k]['time_s']
        sec=min(tm,t)
        r=sample(k,sec)
        z=66 if v else 89
        x=w*.515 if early else w*.50-z*min(0,r[1])*.77
        y=h-56
        track(f,x,y,z,12,False)
        path_progress(f,x,y,z,r)
        dotcar(f,k,sec,x,y,z)
        col=AZ if not j else OR
        if early:
            lab='6 m' if not j else '12 m'
            value=f'{angle(r[3]):.1f}°'
        else:lab=label(f,k);value=f'{sec:.3f} s' if t>=tm else f'{sec:.2f} s'
        f.box(39,29,347,161,W,17,6)
        f.rect(45,35,335,59,col,11)
        f.word(213,62,lab,45,W,border=3)
        f.word(212,138,value,64,f=1,limit=314)
        if early:
            f.sticker(220,273,'2 → 1',227,58,SUN,angle=-5)
        elif t>=tm:
            f.sticker(226,289,('1st' if not j else '2nd') if f.en else ('先着' if not j else '到着'),322,69,SEA if not j else PAPER)
        else:
            f.word(210,246,tr(f,f'{int(r[7])}速',f'GEAR {int(r[7])}'),56,INK,limit=273,border=8,edge=W)
        f.c.restore()
    if v:f.line(0,735,1080,735,INK,11)
    else:f.line(960,126,960,903,INK,11)
    pace=tr(f,'停止','HOLD') if out else ('×0.25' if early else '×1')
    small_top(f,tr(f,'同じ時刻に一速へ','SAME SHIFT TIME') if early else tr(f,'再戦   助走 12 m','REMATCH   12 m'),('1.975 s' if early and out else pace))
    if not early and out:
        f.sticker(652 if v else 1550,735 if v else 71,tr(f,'差は 0.11 秒','0.11 s GAP'),390,52,SUN,angle=-3)

def dialogue(f,key,gt,amp,words,credit=False):
    # Voice identity is carried by casting, phrasing and cadence only.
    v=f.V
    accent=SUN if lines[key][0]=='D' else SEA
    y=1392 if v else 910
    f.rect(0,y,f.w,f.h-y,INK)
    f.rect(0,y,f.w,8,accent)
    maxw=906 if v else 1790
    sz=(70 if v else 73) if not f.en else (62 if v else 67)
    fo=font(1 if f.en else 0,sz)
    cuts=[words]
    if fo.measureText(words)>maxw*1.22 and v:
        ids=[i+1 for i,c in enumerate(words) if c in (' ' if f.en else '、。！？') and i<len(words)-2 and i>1]
        if not ids or min(abs(x-len(words)/2) for x in ids)>len(words)*.27:
            ids=[i+1 for i in range(len(words)-2) if words[i+1] not in '、。！？' and not (words[i].isdigit() or words[i+1].isdigit())]
        cut=min(ids,key=lambda i:abs(i-len(words)/2)) if ids else len(words)//2
        cuts=[words[:cut].strip(),words[cut:].strip()]
    punch=key in ('me','punch','welcome','down','no','fly','clear','round','none','near','stay')
    for i,txt in enumerate(cuts):
        f.word(515 if v else 960,(1550 if v else 985 if credit else 995)+(i-(len(cuts)-1)/2)*(sz+14),txt,sz+(12 if punch else 0),accent if punch else W,limit=maxw)
    if credit:
        f.word(515 if v else 960,1740 if v else 1053,'Kokoro  •  am_fenrir  /  af_heart' if f.en else 'VOICEVOX:ずんだもん   /   VOICEVOX:四国めたん',29,W,limit=899)
    elif v:
        f.word(509,1740,'PIZZA  RUN   /   121°    •    SIMULATION',29,SUN,f=1)
