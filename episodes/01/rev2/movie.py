"""An action-first edit. All vehicle positions are sampled at a fixed 600 Hz."""
from stage import *
from cut import orders
import json,sys
def burst(f,x,y,t):
    for i in range(16):
        a=i*pi/8
        d=145+45*sin(i*3)+t*18
        f.line(x+cos(a)*d,y+sin(a)*d,x+cos(a)*(d+43),y+sin(a)*(d+43),SUN if i%2 else WHITE,10)

def explain(f,k,t,u):
    v=f.V
    w=f.w
    z=111 if v else 101
    ox=492 if v else 1136
    oy=1238 if v else 859
    track(f,ox,oy,z,6)
    a,b=route(GOAL)
    xx,yy=ox+z*a,oy-z*b
    is_angle=k in ('fuji','back')
    small_top(f,tr(f,'高飛車の最大落下角','TAKABISHA  /  JAPAN') if is_angle else tr(f,'お届け先','DELIVERY ADDRESS'),tr(f,'角度のみ再現','ANGLE ONLY'))
    if is_angle:
        cx=ox;cy=oy-z*R
        alpha=GOAL*(ease(t/1.04) if k=='fuji' else 1)
        f.line(cx,cy,cx,oy,INK,6)
        f.line(cx,cy,cx+z*R*sin(alpha),cy+z*R*cos(alpha),INK,6)
        f.poly([(cx+z*1.35*sin(s),cy+z*1.35*cos(s)) for s in np.linspace(0,alpha,48)],RED,13,False)
        f.disk(cx,cy,11,SUN,4)
        f.poly([(cx+z*R*sin(s),cy+z*R*cos(s)) for s in np.linspace(0,alpha,52)],SUN,9,False)
        if k=='back':
            for i in range(3):
                a1=GOAL*(.65+u*.34)-.11*i
                f.trans(cx+z*(R-.49)*sin(a1),cy+z*(R-.49)*cos(a1),.74,-degrees(a1))
                f.filled([(-21,-29),(19,0),(-21,29),(0,0)],SUN,4)
                f.end()
        f.sticker(445 if v else 457,285 if v else 322,'121°',663,161,SUN)
        f.sticker(475 if v else 498,465 if v else 529,tr(f,'逆走チャレンジ','CLIMB IT BACKWARDS'),753,61,W)
        f.sticker(361 if v else 448,1030 if v else 707,tr(f,'半径4mの架空コース','FICTIONAL 4 m ARC'),569,46,SEA,angle=0)
    else:
        f.sticker(482 if v else 487,310 if v else 281,tr(f,'ここに置き配','LEAVE IT HERE'),673,85,PAPER)
        f.sticker(468 if v else 500,486 if v else 479,tr(f,'離れたら失敗！','STAY ON THE RAIL!'),664,63,SUN)
        left=xx-245+24*sin(t*10)
        f.line(left,yy,xx-95,yy,INK,38)
        f.line(left,yy,xx-95,yy,SUN,20)
        f.filled([(xx-104,yy-41),(xx-38,yy),(xx-104,yy+41)],SUN,6)
        f.pizza(left-48,yy,1.44,13)
        f.word(431 if v else 1030,810 if v else 666,'121°',106,INK,f=1,border=12,edge=W)
    f.word(358 if v else 285,1183 if v else 835,tr(f,'助走 6 m','6 m RUN-UP'),48,INK,border=8,edge=W)
def gear(f,x,y,r,number,col,a=0):
    f.trans(x,y,r/100,a)
    pp=[]
    for j in range(12):
        for b,d in [(-.48,79),(-.31,100),(.31,100),(.48,79)]:
            phi=(j+b)*pi/6
            pp.append((d*cos(phi),d*sin(phi)))
    f.filled(pp,col,6)
    f.disk(0,0,57,W,6)
    f.end()
    f.word(x,y,str(number),int(.91*r),INK,f=1)
def gears(f,k,t,u):
    v=f.V
    w=f.w
    top=tr(f,'助走 6 m  /  どっち？','6 m RUN-UP   /   PICK ONE')
    if k=='shift':top=tr(f,'作戦変更','NEW PLAN')
    if k=='twopick':top=tr(f,'変速する回数は？','HOW MANY SHIFTS?')
    if k=='none':top=tr(f,'結果   /   助走 6 m','RESULT    /    6 m')
    small_top(f,top,tr(f,'同じモーター','SAME MOTOR'))
    for j in range(2):
        x=w*(.26 if not j else .73)
        r=145 if v else 166
        y=493 if v else 436
        gear(f,x,y,r,j+1,AZ if j else OR,(1-2*j)*t*39)
        a=[tr(f,'力で登る','POWER'),tr(f,'速さで登る','SPEED')][j]
        if k=='none':
            a=f'{OUT[["power","speed"][j]]["angle_deg"]:.2f}°'
        if k=='twopick':a=label(f,['once','twice'][j])
        f.sticker(x,y+r+108,a,404 if v else 513,60,W,angle=-3 if not j else 3)
    if k=='shift':
        f.sticker(w/2,504 if v else 436,'→',150 if v else 260,86,SUN,angle=0)
    else:f.word(w/2,502 if v else 430,'VS',96 if not v else 78,SUN,f=1,border=13)
    if v:
        f.van(520,1185,487,3,0,OR,stationary=True)
        f.word(521,1272,tr(f,'目標 121°','TARGET 121°'),58,W,border=7)
    else:
        f.word(w/2,825,tr(f,'目標 121°  /  接地したまま登れ','TARGET 121°   /   KEEP CONTACT'),51,W,border=9)
def timing(f,t,u):
    v=f.V
    small_top(f,tr(f,'変速タイミングを総当たり','SHIFT TIMING SEARCH'),tr(f,'同じ車','SAME CAR'))
    x=521 if v else 557
    y=438 if v else 435
    f.sticker(x,y,f'{int(3721*ease(t/1.55)):,}',757,166,SUN)
    f.word(x,y+194,tr(f,'通りの組み合わせ','SHIFT COMBINATIONS'),66,INK,limit=803,border=9,edge=W)
    x2=516 if v else 1412
    y2=994 if v else 468
    f.box(x2-373,y2-241,746,498,PAPER,21,8)
    for j in range(2):
        f.word(x2-278,y2-131+j*219,['1 → 2','2 → 1'][j],47,INK,'l')
        f.box(x2-274,y2-52+215*j,558,23,INK,11,0)
        m=sin(t*(6+j)+j*1.1)*.48+.5 if u<.6 else [.775/1.5,.475/1.5][j]
        f.disk(x2-268+m*537,y2-40+j*215,34,[OR,AZ][j],6)
    f.word(x2+47,y2-135,'0 – 1.5 s',40,GREY2,'l',f=1)
    f.word(x2+47,y2+87,'1.5 – 3 s',40,GREY2,'l',f=1)
GREY2=0xff425578
def why(f,t):
    v=f.V; w=f.w
    small_top(f,tr(f,'失速すると、一速が強い','MORE PUSH AT LOW SPEED'),tr(f,'例   6 m/s','AT 6 m/s'))
    x=512 if v else 944
    y=644 if v else 463
    sc=.604 if v else .98
    f.trans(x,y,sc)
    f.box(-776,-264,1552,550,PAPER,24,8)
    for i,(free,co) in enumerate([(10,OR),(20,AZ)]):
        force=4*C['motor_peak_W']/free*(1-6/free)
        step=-110+i*245
        gear(f,-604,step,83,i+1,co,50*t*(1+i))
        f.rect(-446,step-49,837,98,0xffdad9c9,12)
        f.rect(-446,step-49,837*force/60*ease(t/.68),98,co,12)
        f.word(695,step,f'{force:.1f} N',81,INK,'r',f=1)
    f.end()
    f.sticker(x,y+(319 if v else 371),tr(f,'モーターの駆動力','MOTOR FORCE'),667,53,SEA)
    if v:f.van(505,1248,393,8,t*160)
def longrun(f,k,t,u):
    v=f.V;w=f.w
    small_top(f,tr(f,'初見テスト','UNSEEN TEST'),tr(f,'設定は固定','NO RETUNING'))
    z=58 if v else 95
    x=w*.716
    y=1180 if v else 838
    track(f,x,y,z,12)
    for j,length in enumerate([6,12]):
        xx=x-length*z
        f.line(xx,y,xx,y-176,INK,6)
        f.box(xx-24,y-206,151,77,SUN if j else W,9,5)
        f.word(xx+52,y-167,f'{length} m',42,f=1)
    f.sticker(w*.458 if v else 629,361 if v else 287,'6 m → 12 m',817,105,SUN)
    if k=='clock':
        f.sticker(493 if v else 600,644 if v else 483,tr(f,'変速時刻は同じ','SAME SHIFT TIMES'),807,61,W)
    else:
        f.sticker(493 if v else 600,626 if v else 493,tr(f,'今度はどっちが先？','WHICH ARRIVES FIRST?'),853,58,W)
def endcut(f,k,t,u):
    v=f.V;w=f.w
    x=w*.5; y=680 if v else 445
    if k=='who':
        small_top(f,tr(f,'配達伝票','DELIVERY RECEIPT'),'#0121')
        f.trans(x,y,1 if v else 1.08,-3)
        f.box(-415,-230,856,497,INK,9,0)
        f.box(-430,-249,856,497,PAPER,10,8)
        f.word(-310,-146,'PIZZA  RUN',79,RED,'l',f=1)
        f.pizza(296,-126,1.49,15)
        f.line(-338,-33,332,-33,INK,4)
        f.word(-330,99,tr(f,'注文者','ORDERED BY'),67,INK,'l',limit=433)
        f.word(226,97,'???',95,INK,f=1)
        f.end()
    else:
        factor=1+(.35*ease(t/.18) if k=='punch' else 0)
        f.trans(x,y,factor,-7 if k=='punch' else 0)
        f.box(-248,-223,505,465,0xffb65934,23,9)
        f.box(-260,-240,520,445,PAPER,23,9)
        f.disk(0,-15,195,OR,9)
        f.disk(0,-15,166,SUN,4)
        for i in range(8):
            a=i*pi/4
            f.line(0,-15,189*sin(a),-15+189*cos(a),INK,4)
            f.disk(117*sin(a+.37),-15+117*cos(a+.37),27,RED,4)
            f.disk(55*sin(a+.37),-15+55*cos(a+.37),10,0xff539655,3)
        f.end()
        if k=='punch':
            burst(f,x,y,14)
            f.sticker(x,y+259,tr(f,'配達完了','DELIVERED'),650,84,SUN,angle=-6)

def picture(key,t,dur,v,en,credit=False):
    f=Frame(v,en)
    f.c.drawImage(background(v),0,0)
    u=t/dur
    if key=='drop':
        race(f,'power',1.87+t,1,tr(f,'落ちたら失敗','STAY ON THE RAIL'),'hook')
    elif key in ('address','fuji','back'):explain(f,key,t,u)
    elif key in ('bet','shift','mini','none','twopick'):gears(f,key,t,u)
    elif key in ('power','speed','fly','welcome'):
        k='power' if key in ('power','welcome') else 'speed'
        dt={'welcome':2.8,'fly':2.967}.get(key,0)
        race(f,k,t+dt,1,tr(f,'助走 6 m     /    121°','6 m RUN-UP    /   121°'))
    elif key=='once':
        sec=min(2.22,max(0,t-(dur-2.22)))
        race(f,'once',sec,1 if sec>0 else 0,tr(f,'1回変速   /   61通りの首位','BEST OF 61   /   1 SHIFT'))
    elif key=='near':
        race(f,'once',2.22+.25*t,.25,tr(f,'あと少し！','SO CLOSE!'),'close')
    elif key=='round':
        race(f,'once',2.48+t,1,tr(f,'目標   /   121°','TARGET   /   121°'))
    elif key=='no':
        race(f,'once',OUT['once']['time_s'],0,tr(f,'離脱の瞬間','CONTACT LOST'),'close',False)
        f.sticker(500 if v else 570,469 if v else 687,'120.85° < 121°',759,80,SUN)
    elif key in ('search','method'):timing(f,t,u)
    elif key=='rise':
        race(f,'twice',min(1.973,.413+.5*t),.5,tr(f,'二速へ   /   0.775 s','UPSHIFT   /   0.775 s'))
    elif key in ('freeze','stay'):
        race(f,'twice',1.973,0,tr(f,'垂直の手前で…','JUST BEFORE VERTICAL'),'close')
        f.sticker(513 if v else 656,460 if v else 675,tr(f,'戻す？  そのまま？','SHIFT OR STAY?'),790,65,SUN if key=='freeze' else W)
    elif key in ('down','clear'):
        sec=1.975+t*.25 if key=='down' else 1.975+.25*(1.1+t)
        race(f,'twice',sec,.25,tr(f,'一速に戻す  /  1.975 s','DOWNSHIFT   /   1.975 s'),'close' if key=='down' else 'normal')
        if key=='down':f.sticker(520 if v else 631,472 if v else 664,'2 → 1',436,97,SEA)
    elif key=='why':why(f,t)
    elif key in ('rematch','clock'):longrun(f,key,t,u)
    elif key in ('race','win'):split(f,t if key=='race' else 3.12,out=key=='win')
    elif key in ('early','early2'):
        split(f,min(1.975,1.49+t*.25) if key=='early' else 1.975,True,t>=1.94 or key=='early2')
    elif key in ('who','me','punch'):endcut(f,key,t,u)
    else:raise ValueError(key)
    dialogue(f,key,t,0,lines[key][2 if en else 1],credit)
    return f

def export(name,lang,still=False):
    en=lang=='en'
    v=name!='pizza'
    title=f'{name}-{lang}'
    timeline=json.loads((B/f'{title}.json').read_text())
    if still:
        from PIL import Image
        for i,p in enumerate(timeline):
            d=p['frames']/FPS
            frame=picture(p['key'],.64*d,d,v,en,i==len(timeline)-1)
            im=Image.fromarray(frame.buf)
            im.thumbnail((306,544) if v else (450,254))
            im.convert('RGB').save(B/f'{title}-{i:02d}.jpg',quality=94)
        return
    def draw(t):
        frame=round(t*FPS)
        shot=next(a for a in reversed(timeline) if round(a['at']*FPS)<=frame)
        return picture(shot['key'],t-shot['at'],shot['frames']/FPS,v,en,shot is timeline[-1])
    frames=sum(i['frames'] for i in timeline)
    print(title,frames,flush=True)
    encode(B/f'{title}.mp4',frames/FPS,draw,v,B/f'{title}.wav')

if __name__=='__main__':
    for arg in [a for a in sys.argv[1:] if a!='--still'] or [f'{n}-{l}' for n in orders for l in ('ja','en')]:
        export(*arg.split('-'),still='--still' in sys.argv)
