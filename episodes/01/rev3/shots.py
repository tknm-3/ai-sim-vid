from stage import *
from lines import lines
import photos

@lru_cache(2)
def photo(i):
    p=photos.get(i)
    return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(p))).makeRasterImage()
def actual(f,i,u):
    v=f.V;h=1392 if v else 910
    p=photo(i)
    z=max(f.w/p.width(),h/p.height())*(1.03+.035*u)
    x=(f.w-p.width()*z)*(.79 if i and v else .07 if v else .5)
    y=(h-p.height()*z)*(.38 if i else .26)
    f.c.drawImageRect(p,sk.Rect.MakeXYWH(x,y,p.width()*z,p.height()*z),sk.SamplingOptions(sk.FilterMode.kLinear))
    author=photos.files[i][0]
    f.rect(0,h-62,f.w,62,0xd8121e32)
    f.word(f.w/2,h-33,'Photo  •  '+author+'   /   CC BY 2.0   /   cropped',34,W,f=1,limit=f.w-48)
    top(f,tr(f,'富士急ハイランド　高飛車','FUJI-Q   /   TAKABISHA'),tr(f,'実際の写真','PHOTO'))
    if i:
        f.sticker(f.w*.44,1042 if v else 633,tr(f,'ここにピザ!?','PIZZA HERE?!'),895,110,SUN,angle=-5)
    else:
        f.sticker(801 if v else 1380,366 if v else 312,'43 m',421 if v else 539,116 if v else 139,SUN)
        f.sticker(768 if v else 1390,528 if v else 520,tr(f,'頂上へ！','TO THE TOP!'),508 if v else 643,75,W)
def blueprint(f,t):
    v=f.V;z=21.6 if v else 15.4;ox=244 if v else 920;oy=1314 if v else 878
    top(f,tr(f,'高飛車  /  急降下を逆走','TAKABISHA  /  IN REVERSE'),tr(f,'模式図','MODEL'))
    structure(f,ox,oy,z)
    x=ox+16.45*z;y=oy-35.7*z
    for d in [0,4.3,8.6]:
        s=cl(t/1.47)*TOP-d
        if 0<s<TOP:
            a,b,th,_=route(s)
            chevron(f,ox+a*z,oy-b*z,-deg(th),.93,CRIMSON)
    xx=ox+SHELF*z
    yy=oy-(H+1.32)*z
    f.line(xx-291,yy,xx-63,yy,INK,11)
    f.filled([(xx-86,yy-24),(xx-32,yy),(xx-86,yy+24)],SUN,6)
    f.sticker(xx-468,yy,tr(f,'頂上 43 m','TOP 43 m'),421,64,SUN)
    f.line(x-223,y+138,x+34,y+112,INK,8)
    f.disk(x+34,y+112,14,CRIMSON,5)
    f.sticker(x-341,y+141,'121°',347,91,W)
    px=252 if v else 482
    py=952 if v else 628
    f.sticker(px+16,py,tr(f,'下から登る！','CLIMB UP!'),466 if v else 678,67,SUN,INK)
    f.word(px,py+126,tr(f,'受け取り台は架空','FICTIONAL SHELF'),44,INK,limit=413 if v else 589,border=7,edge=W)
def rule(f,k,t):
    v=f.V
    dock(f,1,0,False,t,empty=k!='rule',truck=True,kind='plain')
    if k=='rule':
        top(f,tr(f,'配達のルール','DELIVERY RULE'),tr(f,'頂上 43 m','AT 43 m'))
        f.sticker(508 if v else 962,375 if v else 197,tr(f,'箱を台に残せ！','BOX ON THE SHELF!'),921 if v else 1157,80 if v else 89,SUN,angle=-2)
        for i in range(3):chevron(f,(465 if v else 908)+i*(54 if v else 67)+14*sin(6*t),709 if v else 355,0,.78,SUN)
    else:
        top(f,tr(f,'車だけなら？','JUST THE TRUCK?'),tr(f,'判定例','EXAMPLE'))
        seal(f,522 if v else 964,431 if v else 269,122,False)
        badge(f,530 if v else 1526,641 if v else 242,tr(f,'箱がない','NO PIZZA'),518,108,REDINK,W,67)
def mech(f,k,t,u):
    v=f.V
    pair=k in ('pick','half','onebet')
    if pair:
        a,b=(['plain','upper'] if k=='onebet' else ['dual','dual'])
        for i,kind in enumerate((a,b)):
            x=f.w*(.26 if i==0 else .74)
            z=159 if v else 222
            y=732 if v else 560
            f.line(x-1.415*z,y,x+1.415*z,y,INK,z*.161)
            f.line(x-1.415*z,y,x+1.415*z,y,W,z*.050)
            van(f,x,y,z,0,t*258,kind)
            if k=='onebet':label=tr(f,'普通','NORMAL') if not i else tr(f,'挟む','CLAMP')
            else:label='AI' if i else tr(f,'人間  50 : 50','US  50 / 50')
            f.sticker(x,y+.98*z,label,440 if v else 590,60 if v else 71,SUN if i else W,angle=3 if i else -3)
        f.word(f.w*.5,607 if v else 455,'VS',69 if v else 99,SUN,f=1,border=12)
        top(f,tr(f,'どっちが届く？','PICK A WINNER'),tr(f,'同じ車体','SAME CAR'))
        if v:f.word(540,1129,tr(f,'高さ 43 m','43 m HIGH'),76,W,border=10)
        return
    drive=k=='share'
    n=8 if drive else 1
    x=504 if v else 966
    z=219 if v else 246
    y=928 if v else (510 if k in ["idea","grip"] else 568)
    gap=1 if k not in ['idea','grip'] else (.38 if k=='idea' else .38+.62*ease(t/.66))
    if v and k=="grip":gap=.19+.81*ease(t/.66)
    f.line(0,y,f.w,y,INK,.173*z)
    f.line(0,y,f.w,y,LITE,.046*z)
    van(f,x,y,z,0,t*175,'dual' if drive else 'upper',gap)
    lab={'idea':tr(f,'コースターの仕組み','COASTER WHEELS'),'grip':tr(f,'上下から挟む','PINCH THE RAIL'),'idle':tr(f,'上だけ駆動','TOP DRIVE'),'share':tr(f,'上下とも駆動','POWER BOTH')}[k]
    top(f,lab,tr(f,'模式図','DIAGRAM'))
    if k in ('idea','grip'):
        for i in (-1,1):
            f.disk(x+i*.78*z,y+z*(.326+.99*(1-gap)),z*.333,0x00ffffff,11,CRIMSON)
        xx=495 if v else 356
        yy=419 if v else 362
        f.sticker(xx,yy,tr(f,'下にも車輪','LOWER WHEELS') if k=='idea' else tr(f,'ギュッ！','CLAMP!'),639 if v else 529,66,SUN,angle=-4)
        if k=='grip':
            for i in (-1,1):chevron(f,x+i*1.41*z,y+.51*z+.07*z*sin(t*9),-90,1.25,SUN)
    else:
        for i in (-1,1):
            if i<0 or drive:
                for j in range(2):chevron(f,x+z*(1.3+.24*j)+11*sin(11*t),y+i*.35*z,0,.84,SUN)
        up=tr(f,'駆動','DRIVE');low=up if drive else tr(f,'押さえるだけ','FREE ROLL')
        for i,txt in enumerate([up,low]):
            if v:xx=521;yy=447 if not i else 1212
            else:xx=402;yy=y-135 if not i else y+143
            badge(f,xx,yy,txt,463 if v else 481,106,SUN if not i or drive else CREAM,INK,54)
def stack(f,t,k):
    v=f.V
    n=min(8,1+int(t*8)) if k=='order' else 8
    x=527 if v else 960
    y=1155 if v else 754
    z=274 if v else 212
    top(f,tr(f,'追加注文','NEW ORDER'),tr(f,'次の配達','NEXT RUN'))
    f.line(x-1.8*z,y,x+1.8*z,y,INK,.16*z)
    van(f,x,y,z,0,0,'upper')
    pizza_boxes(f,x,y-1.32*z,z,n if n==8 else 1)
    if n<8:
        for j in range(1,n):pizza_boxes(f,x,y-(1.32+j*.175)*z,z,1)
    f.sticker(514 if v else 421,268 if v else 427,tr(f,f'{n} 枚',f'× {n}'),521,139,SUN,angle=-6)
    f.word(531 if v else 1503,1305 if v else 397,'13.5 kg' if n==8 else '',86,INK,border=11,edge=W)
