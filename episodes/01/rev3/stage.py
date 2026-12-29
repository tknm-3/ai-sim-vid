"""Side elevation, delivery truck and receipt camera. Only replays saved physical states."""
from pen import *
OUT=load('results.json')
LOCK=load('lock.json')
BENCH=load('bench.json')
OUT.update(BENCH['display'])
@lru_cache(6)
def poses(k):
    with np.load(D/f'{k}.npz') as h:return h['states']
def at(k,t):
    a=poses(k)
    return a[min(len(a)-1,max(0,round(t*HZ)))]
def cubes(f):
    return tr(f,'枚','')
def style(f,k):
    return {'plain':tr(f,'普通のタイヤ','REGULAR TIRES'),'upper':tr(f,'上だけ駆動','TOP DRIVE'),'dual':tr(f,'上下で駆動','BOTH POWERED')}[OUT[k]['mode']]
def count(f,n):return tr(f,f'ピザ {n}枚',f'{n} PIZZA'+('S' if n>1 else ''))
# Use a uniformly sampled line for display. Dynamics uses exact arcs and lines.
curve=[route(i) for i in np.linspace(-10,STOP+1.27,198)]
def structure(f,ox,oy,z,large=False,shelf=True):
    def p(a,b):return ox+a*z,oy-b*z
    def beam(x1,y1,x2,y2,thick=.23):
        a=p(x1,y1);b=p(x2,y2)
        if min(a[1],b[1])>f.h or max(a[1],b[1])<-10:return
        f.line(*a,*b,STEEL,thick*z+2.)
        f.line(*a,*b,LITE,thick*z*.67)
    # The lift tower and the return side are deliberately drawn behind the drop.
    for i in range(10):
        j=.5+4.15*i
        beam(22.7,j,26.35,j+4.15,.18)
        beam(22.7,j+4.15,26.35,j,.18)
        beam(22.7,j,26.35,j,.33)
    for a in (22.7,26.35):beam(a,0,a,42,.44)
    for start,tip in [(12,24),(24,33),(27,43),(34,45),(35.5,51),(39,52),(41.15,55)]:
        a,b,_,_=route(tip)
        beam(22.7,start,a,b,.30)
    for a in [3,9,14,17.5]:
        b=1+r1-math.sqrt(r1*r1-a*a)
        beam(a,0,a,b,.41)
        if a>=9:beam(a-2,0,a,b,.2)
    # Vertical chain lift curves into the crest (drawn separately from the delivery spur).
    rear=[p(X,43)]+[p(X+3*sin(t),40+3*cos(t)) for t in np.linspace(0,pi/2,31)]+[p(X+3,0)]
    f.poly(rear,0xff405774,max(6,z*.30),False)
    f.poly(rear,LITE,max(2,z*.091),False)
    strip=[p(a,b) for a,b,_,_ in curve]
    thick=max(z*.205,14 if not large else 20)
    f.poly(strip,INK,thick,False)
    f.poly(strip,0xfff8f5d9,thick*.32,False)
    if shelf:
        x,y=p(SHELF,H+1.32)
        platform(f,x,y,z)
        if not large:
            chevron(f,x,y-41,90,.96,SUN)

def draw_car(f,r,ox,oy,z,kind,n,scale=1):
    t,s,x,y,a,v,_,_,_,frac,ok,_=r[:12]
    dx=ox+z*x;dy=oy-z*y
    size=scale*z
    van(f,dx,dy,size,deg(a),deg(s/.29),kind)
    pizza_boxes(f,dx-sin(a)*1.32*size+frac*C['transfer_m']*z,dy-cos(a)*1.32*size,size,n,a=deg(a))

def number_card(f,x,y,w,text,sub,bg=SUN):
    f.box(x-w/2,y-97,w,194,INK,20,6)
    f.word(x,y-50,sub,43,W,limit=w-40)
    f.word(x,y+30,text,88,bg,limit=w-38,f=1)
def gauge(f,k,r):
    v=f.V
    y=r[3];fail=r[11]
    if v:
        f.box(45,159,969,110,INK,19,5)
        f.word(78,211,f'{y:.1f} m',53, W,'l',limit=203,f=1)
        f.line(317,215,805,215,0xff5f6d85,22)
        a=317+488*y/H
        f.line(317,215,a,215,SUN,22)
        f.disk(a,215,20,CRIMSON if fail else SUN,3)
        f.word(926,210,'43 m',53,SUN,limit=150,f=1)
    else:
        f.box(55,152,377,657,0xEEfffbee,22,6)
        f.word(244,218,tr(f,'頂上  43 m','TOP  43 m'),52,INK,limit=319)
        pts=[(149+a*6.60,648-b*8.1) for a,b,_,_ in curve]
        f.poly(pts,0xff97aabe,13,False)
        f.disk(pts[-1][0],pts[-1][1],16,SUN,5)
        m=(149+r[2]*6.60,648-r[3]*8.1)
        f.disk(*m,26,CRIMSON,5)
        f.disk(*m,9,W,0)
        f.word(245,731,f'{y:.1f} m',76,INK,limit=347,f=1)
def exterior(f,k,t,mult,fail=False):
    v=f.V
    row=OUT[k]
    r=at(k,t)
    z=77 if v else 85
    ox=(f.w*(.56 if v else .627))-r[2]*z
    oy=(884 if v else 571)+r[3]*z
    if r[3]>38:
        ox-=(135 if v else 209)*ease((r[3]-38)/5)
    structure(f,ox,oy,z,True)
    draw_car(f,r,ox,oy,z,row['mode'],row['pizzas'],1.24)
    gross=row['pizzas']
    top(f,('AI' if k=='ai' else style(f,k))+'   /   '+count(f,gross),f'×{mult:g}' if mult else tr(f,'停止','HOLD'))
    gauge(f,k,r)
    if k=='rescue' and 25<r[3]<33:
        y=oy-OUT['extra']['peak_m']*z
        for j in range(24):
            x=55+j*85
            f.line(x,y,x+45,y,REDINK,7)
        if y>338 and y<(1250 if v else 825):
            badge(f,261 if v else 708,y-44,'28.1 m',252,82,W,REDINK,52)
    if fail or r[11]:
        badge(f,302 if v else 723,1273 if v else 806,tr(f,'失速！','STALLED'),416,105,REDINK,W,73)

def result(f,k,t,phase='done'):
    n=OUT[k]['pizzas'];v=f.V
    row=OUT[k];good=row['status']=='delivered'
    if good:
        r=at(k,t)
        ok=bool(r[10])
        off=max(0,STOP-r[1])
        dock(f,n,r[9],ok,t,kind=row['mode'],offset=off)
        head=tr(f,'頂上に停車','PARKED') if off<.001 else tr(f,'頂上へ','ARRIVING')
        if .001<r[9]<1:head=tr(f,'荷下ろし中','UNLOADING')
        if r[9]==1:head=tr(f,'受け取り確認','CHECKING')
        if ok:head=tr(f,'配達成功！','DELIVERED!')
        col=MINT if ok else SUN
        top(f,head,'43 m',col)
        if v:badge(f,540,271,count(f,n),460,106,CREAM,INK,60)
        if ok:
            badge(f,547 if v else 1669,442 if v else 167,tr(f,f'{n}枚 到着',f'{n} ON SHELF'),530 if v else 393,140 if v else 112,GREEN,W,75 if v else 61)
    else:
        # Same shelf, same angle. Nothing is placed on it when a truck rolls back.
        dock(f,n,0,False,t,True,False)
        top(f,tr(f,'配達失敗','NO DELIVERY'),tr(f,'頂上 43 m','TOP 43 m'),0xffffa394)
        badge(f,538 if v else 1470,343 if v else 210,tr(f,'台は空っぽ','EMPTY SHELF'),648 if v else 598,151 if v else 134,REDINK,W,78 if v else 69)
        number_card(f,297 if v else 620,595 if v else 262,448,f"{row['peak_m']:.1f} m",tr(f,'最高到達点','PEAK HEIGHT'))
def arrival(f,k,t):
    # Exact same scale, x co-ordinate and shelf between cuts. Let the viewer read the transfer.
    result(f,k,OUT[k]['stop_s']-.42+t)
def foot(f,words,role='D',punch=False,credit=False):
    v=f.V
    accent=SUN if role=='D' else SEA
    y=1392 if v else 910
    f.rect(0,y,f.w,f.h-y,INK)
    f.rect(0,y,f.w,8,accent)
    sz=72 if not f.en else 64
    cuts=[words]
    if v and font(1 if f.en else 0,sz).measureText(words)>1010:
        def allowed(i):return i>=2 and i<=len(words)-2 and (words[i-1]==' ' if f.en else words[i] not in '、。！？っゃゅょー' and not (words[i].isdigit() and words[i-1].isdigit()))
        ids=[i for i in range(len(words)) if allowed(i)]
        if ids:
            at=min(ids,key=lambda i:abs(i-len(words)/2)-(2.3 if words[i-1] in '、。！？' else 0))
            cuts=[words[:at].strip(),words[at:].strip()]
    if v and not f.en:
        breaks={'富士急の「高飛車」に、ピザ一枚？':'富士急の「高飛車」に、|ピザ一枚？','置き配で。高さ43メートルの、てっぺんに。':'置き配で。高さ43メートルの、|てっぺんに。','この台にピザが残れば、配達完了。':'この台にピザが残れば、|配達完了。','普通のタイヤか、レールを挟むか。':'普通のタイヤか、|レールを挟むか。','普通のタイヤで、一気に登るぞ！':'普通のタイヤで、|一気に登るぞ！','そっか、上下でレールを挟むんだ！':'そっか、上下で|レールを挟むんだ！','高飛車のてっぺんに、ピザ八枚？':'高飛車のてっぺんに、|ピザ八枚？','AIは、力の分け方を十万回練習。':'AIは、力の分け方を|十万回練習。','半々とAI。弱いモーターでも届くのは？':'半々とAI。|弱いモーターでも届くのは？','力を少しずつ絞ると、両方とも限界は同じ。':'力を少しずつ絞ると、|両方とも限界は同じ。','じゃあ速さで勝負！ あれ、AIが下に振った！':'じゃあ速さで勝負！|あれ、AIが下に振った！','ここ、上のタイヤが滑りやすいの。':'ここ、上のタイヤが|滑りやすいの。','半々より、AIが約一秒半早い。':'半々より、|AIが約一秒半早い。','ずっと下に八割でも、いけたりして。':'ずっと下に八割でも、|いけたりして。','やってみた。AIと同タイム。':'やってみた。|AIと同タイム。'}
        if words in breaks:cuts=breaks[words].split('|')
    for j,txt in enumerate(cuts):
        f.word(511 if v else 960,(1543 if v else 983 if credit else 993)+(j-(len(cuts)-1)/2)*95,txt,sz+9*punch,accent if punch else W,limit=932 if v else 1794)
    if credit:f.word(511 if v else 960,1717 if v else 1050,'Kokoro  •  am_fenrir  /  af_heart' if f.en else 'VOICEVOX:ずんだもん   /   VOICEVOX:四国めたん',31,W,limit=932)
    elif v:f.word(511,1723,'PIZZA RUN   /   TAKABISHA    •    SIMULATION',29,SUN,f=1)
