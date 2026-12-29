"""2D vector artwork. Rendering consumes immutable pose arrays; no stepping."""
from functools import lru_cache
from math import sin,cos,pi,ceil,floor
from pathlib import Path
import os,subprocess
import numpy as np
import skia as sk
from sim import C,R,outline,ROOT
B=ROOT/'build'
B.mkdir(exist_ok=True)
FPS=30
INK=0xff132435
GREY=0xff526371
LIN=0xffcbd3d2
PAPER=0xfff5f4ed
WHITE=0xffffffff
BLUE=0xff1670e4
NAVY=0xff074ea8
ORANGE=0xffff6829
RUST=0xffbc3905
YELLOW=0xffffdb48
MINT=0xff7df0c3
HUMAN={'circle':'真円','square':'四角','triangle':'三角','dodecagon':'正十二角形'}
jp=sk.Typeface.MakeFromFile(os.getenv('JP_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
latin=sk.Typeface.MakeFromFile('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf')
mono=sk.Typeface.MakeFromFile('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf')
assert jp and latin and mono

@lru_cache(128)
def font(f,sz):
    return sk.Font([jp,latin,mono][f],sz)
@lru_cache(256)
def paint(col,width=0):
    p=sk.Paint(Color=col,AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

class Frame:
    def __init__(self,vert=False,w=None,h=None):
        self.V=vert
        self.w=w or (1080 if vert else 1920)
        self.h=h or (1920 if vert else 1080)
        self.buf=np.empty((self.h,self.w,4),dtype='uint8')
        self.c=sk.Canvas(self.buf)
        self.c.clear(PAPER)
    def rect(self,x,y,w,h,col=INK,r=0,stroke=0):
        self.c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,paint(col,stroke))
    def line(self,x,y,X,Y,col=INK,w=2):
        self.c.drawLine(x,y,X,Y,paint(col,w))
    def poly(self,pts,col=INK,stroke=0,close=True):
        p=sk.Path()
        p.moveTo(*pts[0])
        for v in pts[1:]: p.lineTo(*v)
        if close:p.close()
        self.c.drawPath(p,paint(col,stroke))
    def circle(self,x,y,r,col=INK,stroke=0):
        self.c.drawCircle(x,y,r,paint(col,stroke))
    def txt(self,x,y,t,sz=48,col=INK,align='c',f=0,limit=None):
        t=str(t)
        fo=font(f,round(sz))
        length=fo.measureText(t)
        if limit and length>limit:
            fo=font(f,max(10,floor(sz*limit/length)))
            length=fo.measureText(t)
        dx={'c':.5,'l':0,'r':1}[align]*length
        self.c.drawString(t,x-dx,y+fo.getSize()*(.36 if f else .37),fo,paint(col))
    def save(self,p):
        sk.Image.fromarray(self.buf).save(str(p),sk.kPNG)
    def header(self,title,tag='01',right='',progress=0):
        if self.V:
            self.rect(0,0,1080,300,INK)
            self.txt(68,102,'発明実験室   /   01',39,YELLOW,'l')
            self.txt(995,104,right,39,WHITE,'r',limit=480)
            self.txt(530,206,title,79,WHITE,limit=942)
            self.rect(0,287,1080*progress,13,YELLOW)
        else:
            self.rect(0,0,1920,149,INK)
            self.rect(55,35,119,77,YELLOW,6)
            self.txt(115,74,tag,45,INK,f=0,limit=110)
            self.txt(215,70,title,67,WHITE,'l',limit=1180)
            self.txt(1855,73,right,44,YELLOW,'r',limit=440)
            self.rect(0,141,1920*progress,8,YELLOW)
    def footer(self,lines,credit=False):
        if isinstance(lines,str):lines=[lines]
        if self.V:
            self.rect(0,1480,self.w,440,INK)
            for j,line in enumerate(lines):
                self.txt(510,1612+(j-(len(lines)-1)/2)*84,line,64,WHITE,limit=905)
            self.txt(510,1770,'VOICEVOX:四国めたん' if credit else 'AI  発明実験室     /     タイヤ編',33,YELLOW)
        else:
            self.rect(0,913,self.w,167,INK)
            for j,line in enumerate(lines):
                self.txt(960,992+(j-(len(lines)-1)/2)*68,line,55,WHITE,limit=1780)
    def wheel(self,x,y,r,shape,a,color,outer=INK,spokes=False,icon=False):
        h=outline(shape)
        self.c.save()
        self.c.translate(x,y)
        self.c.rotate(-a*180/pi)
        pts=[(u/R*r,-v/R*r) for u,v in h]
        thickness=max(1,r*(.066 if not icon else .085))
        for fill,stroke in [(color,0),(outer,thickness)]:
            if pts:self.poly(pts,fill,stroke)
            else:self.circle(0,0,r,fill,stroke)
        if spokes:
            for i in range(12):
                t=i*pi/6
                l=r*shape[i]/max(shape)
                self.line(0,0,l*cos(t),-l*sin(t),INK,3)
                self.circle(l*cos(t),-l*sin(t),r*.041,WHITE)
                self.circle(l*cos(t),-l*sin(t),r*.041,INK,3)
        if not icon:
            # rotation fiducial points along the longest ray
            if isinstance(shape,list):self.c.rotate(-30*shape.index(max(shape)))
            self.line(0,0,.78*r,0,WHITE,.115*r)
            self.circle(0,0,.295*r,INK)
            self.circle(0,0,.165*r,WHITE)
            self.circle(.74*r,0,.092*r,WHITE)
        self.c.restore()
    def car(self,poses,x,y,z,gene,col):
        def pt(j):
            u,v,t=poses[j]
            return (x+u*z,y-v*z,-t*180/pi)
        X,Y,degrees=pt(0)
        self.c.save()
        self.c.translate(X,Y)
        self.c.rotate(degrees)
        self.c.scale(z,z)
        # All decorative features are attached to the rigid 2.08 m beam.
        self.poly([(-1.04,-.12),(.95,-.12),(1.04,-.04),(1.04,.12),(-1.04,.12)],INK)
        self.rect(-.98,-.086,1.89,.14,0xffaebbc3,.02)
        self.rect(-.42,-.083,.84,.135,WHITE,.015)
        for i in range(4):
            self.poly([(-.22+.12*i,-.047),(-.15+.12*i,-.047),(-.20+.12*i,.02),(-.27+.12*i,.02)],GREY)
        self.poly([(-.55,.10),(.55,.10),(.33,.20),(-.33,.20)],GREY)
        for j in [1,2]:
            A,H,_=pt(j)
            self.line((j*2-3)*.58,.07,(j*2-3)*.78,.29,INK,.092)
        self.c.restore()
        for j in [1,2]:
            X,Y,ang=pt(j)
            self.wheel(X,Y,R*z,gene,poses[j,2],col)
    def road(self,x,y,z,bounds,steps=(),labels=True):
        l,t,r,b=bounds
        self.c.save()
        self.c.clipRect(sk.Rect.MakeLTRB(l,t,r,b))
        for i in range(floor((l-x)/z),ceil((r-x)/z)+1):
            pos=x+i*z
            self.line(pos,t,pos,b,0xffdce1de,1.5)
            if i==0:self.line(pos,t,pos,b,0xff95a8ae,3)
        for j in range(1,15):
            if y-j*z*.5<t:break
            self.line(l,y-j*z*.5,r,y-j*z*.5,0xffe1e5de,1)
        for i,(u,v) in enumerate([(-100,0),*steps]):
            top=y-z*v
            start=max(l,x+z*u)
            end=min(r,x+z*(steps[i][0] if i<len(steps) else 100))
            if end<=start: continue
            self.rect(start,top,end-start+1,b-top+1,0xffd9e0df)
            self.rect(start,top,end-start+1,7,INK)
            if i and start>l+1:
                self.rect(start,top,9,(v-(steps[i-2][1] if i>1 else 0))*z,INK)
            jump=1 if z>=108 else (2 if z>=61 else 5)
            for k in range(ceil((start-x)/z),ceil((end-x)/z)):
                a=x+z*k
                self.rect(a,top,3,16,INK)
                if labels and k%jump==0 and start+26<a<end-26:
                    self.txt(a,top+33,str(k),28,GREY,f=2)
        self.c.restore()

def race(f,items,sec,title,tag,caption,speed='×1',steps=(),credit=False,follow=False):
    """Shared metric camera for every lane, a common clock and identical scale."""
    poses=[a['states'][min(len(a['states'])-1,max(0,round(sec*C['hz'])))] for a in items]
    lo,hi=min(m[0,0] for m in poses),max(m[0,0] for m in poses)
    size=len(items)
    v=f.V
    y0=315 if v else 160
    space=((1464 if v else 903)-y0)/size
    left=28 if v else 437
    right=1015 if v else 1885
    span=right-left
    scale=min((space-(175 if v else 59))/1.21,span/(max(hi-lo,0)+3.24))
    if steps:scale=min(scale,128)
    if follow and not v:scale=155
    if v:scale=min((space-212)/1.15,span/3.35)
    f.header(title,tag,f'{sec:04.2f} s    {speed}',sec/8)
    for j,(item,m) in enumerate(zip(items,poses)):
        y=y0+j*space
        g=item['gene']
        col=BLUE if isinstance(g,str) else ORANGE
        name=item['label']
        d=m[0,0]
        anchor=(left+right)/2-((lo+hi)/2 if not v else d)*scale
        if not steps and not v and not follow:
            anchor=left+1.54*scale-lo*scale
        if follow and not v:anchor=(left+right)/2-d*scale
        ground=y+space-57
        if steps:
            ground+=scale*max(0,m[0,1]-.69)
        f.c.save()
        top=y+(146 if v else 0)
        f.c.clipRect(sk.Rect.MakeLTRB(left,top,right,y+space-6))
        f.road(anchor,ground,scale,(left,top,right,y+space-6),steps)
        f.car(m,anchor,ground,scale,g,col)
        f.c.restore()
        if v:
            f.rect(64,y+123,893,13,LIN,6)
            f.rect(64,y+123,893*min(1,max(0,d)/25),13,col,6)
            f.wheel(104,y+65,52,g,0,col,icon=True)
            f.txt(191,y+68,name,61,align='l',limit=380)
            f.txt(949,y+68,f'{d:.2f} m',62,INK,'r',1)
        else:
            f.rect(43,y+8,370,space-22,WHITE,15)
            if follow:
                f.rect(74,y+space-36,307,11,LIN,5)
                f.rect(74,y+space-36,307*max(0,d)/25,11,col,5)
            f.wheel(109,y+space*.32,44,g,0,col,icon=True)
            f.txt(173,y+space*.32,name,48,INK,'l',limit=225)
            f.txt(230,y+space*.70,f'{d:.2f} m',58,INK,f=1,limit=335)
        f.line(42,y+space-3,f.w-42,y+space-3,LIN,2)
    f.footer(caption,credit)

def encode(path,duration,draw,vert=False,sound=None):
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920' if vert else '1920x1080',
         '-pixel_format','rgba','-r',str(FPS),'-i','-']
    if sound:cmd+=['-i',str(sound),'-c:a','aac','-b:a','160k','-ar','48000']
    cmd+=['-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
          '-movflags','+faststart',str(path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for j in range(round(duration*FPS)):
            frame=draw(j/FPS)
            proc.stdin.write(memoryview(frame.buf).cast('B'))
    finally:
        proc.stdin.close()
        assert proc.wait()==0
