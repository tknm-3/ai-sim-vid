"""Original geometric animation assets for the 121-degree PIZZA RUN."""
import sys,math
from functools import lru_cache
from math import sin,cos,pi,radians,degrees
from gearbox import ROOT,C,D,load,R,GOAL,L,HZ
sys.path.insert(0,str(ROOT.parent))
from art import Frame as Base,paint,font,sk,WHITE,encode,FPS
import numpy as np
B=ROOT/'build'
INK=0xff162036
BLACK=0xff10162a
SUN=0xffffdb45
OR=0xffff6a32
RED=0xffe53737
AZ=0xff2480ec
SEA=0xff22e3ca
PAPER=0xfffff7dc
CLOUD=0xfffff8ed
W=WHITE
PINK=0xffff8192
SKY=0xff9eddf6
TURQ=0xff247e9c
def cl(t): return min(1.,max(0.,t))
def ease(t):
    t=cl(t);return t*t*(3-2*t)
def jump(t):
    t=cl(t)
    return 1+2.35*(t-1)**3+1.35*(t-1)**2
class Frame(Base):
    def __init__(self,vert=False,en=False,w=None,h=None):
        super().__init__(vert,w,h)
        self.en=en
        self.H=1580 if vert else 974
    def trans(self,x,y,sc=1,angle=0):
        self.c.save();self.c.translate(x,y);self.c.rotate(angle);self.c.scale(sc,sc)
    def end(self):self.c.restore()
    def box(self,x,y,w,h,col,r=10,edge=5,out=INK):
        self.rect(x,y,w,h,col,r)
        if edge:self.rect(x,y,w,h,out,r,edge)
    def disk(self,x,y,r,col,edge=5,out=INK):
        self.circle(x,y,r,col)
        if edge:self.circle(x,y,r,out,edge)
    def oval(self,x,y,w,h,col,edge=0):
        rect=sk.Rect.MakeXYWH(x-w,y-h,w*2,h*2)
        self.c.drawOval(rect,paint(col))
        if edge:self.c.drawOval(rect,paint(INK,edge))
    def filled(self,pts,col,edge=5):
        self.poly(pts,col)
        if edge:self.poly(pts,INK,edge)
    def word(self,x,y,t,sz=60,col=INK,align='c',limit=None,f=None,border=0,edge=INK):
        if f==None:f=1 if t.isascii() or self.en else 0
        fo=font(f,int(sz))
        if limit and fo.measureText(t)>limit:
            fo=font(f,max(11,int(sz*limit/fo.measureText(t))-1))
        length=fo.measureText(t)
        x-=length*{'c':.5,'l':0,'r':1}[align]
        y+=fo.getSize()*(.36 if f else .37)
        if border:self.c.drawString(t,x,y,fo,paint(edge,border))
        self.c.drawString(t,x,y,fo,paint(col))
    def streak(self,x,y,w,h,col):
        self.poly([(x+19,y),(x+w,y),(x+w-19,y+h),(x,y+h)],col)
    def sticker(self,x,y,txt,w,sz=60,bg=SUN,col=INK,angle=-3):
        self.trans(x,y,1,angle)
        self.rect(-w/2+6,-sz*.79+9,w,sz*1.59,INK,12)
        self.box(-w/2,-sz*.79,w,sz*1.59,bg,12,5)
        self.word(0,-1,txt,sz,col,limit=w-38)
        self.end()
    def pizza(self,x,y,sc=1,a=0):
        self.trans(x,y,sc,a)
        self.filled([(-40,-27),(41,-27),(3,51)],SUN,5)
        self.box(-48,-40,96,23,OR,11,5)
        for px,py in [(-18,-7),(17,-6),(2,18)]:
            self.disk(px,py,8.4,RED,1.8)
        self.end()
    def van(self,x,y,size,angle,spin,color=OR,flight=False,t=0,stationary=False):
        # Symbol for the point mass. Center of the wheelbase marks the path.
        self.trans(x,y,size/258,-angle)
        if not flight and not stationary:
            for k in range(3):
                xx=-150-k*22-(t*450+20*k)%48
                self.line(xx,-34-24*k,xx-46-20*k,-34-24*k,W,5)
        self.filled([(-117,-86),(-12,-86),(0,-120),(62,-120),(101,-74),(124,-60),(127,-30),(115,-23),(-120,-23)],color,7)
        self.filled([(12,-108),(55,-108),(84,-74),(12,-74)],0xff343b58,5)
        self.poly([(27,-104),(44,-104),(62,-78),(46,-78)],0xff99f4f4)
        self.rect(-113,-61,220,11,PAPER)
        self.box(-123,-128,110,53,0xffffcc54,6,6)
        self.rect(-118,-115,100,10,RED)
        self.box(-129,-137,122,20,PAPER,4,5)
        self.line(-92,-135,-92,-78,INK,7)
        self.line(-38,-135,-38,-78,INK,7)
        self.box(-131,-44,263,16,INK,4,0)
        self.disk(1,-59,28,PAPER,5)
        self.pizza(1,-59,.39,-11)
        self.box(108,-64,19,18,SUN,5,4)
        for i in [-1,1]:
            self.trans(i*79,-35,1,spin)
            self.disk(0,0,35,BLACK,3)
            self.disk(0,0,23,W,2)
            self.disk(0,0,12,0xff687da3,4)
            self.line(0,-29,0,-13,SUN,8)
            self.end()
        self.end()

@lru_cache(4)
def background(vert):
    f=Frame(vert)
    w,h=f.w,f.H
    f.c.clear(0xff9ce1fb)
    f.c.drawRect(sk.Rect.MakeWH(w,h),sk.Paint(Shader=sk.GradientShader.MakeLinear([(0,0),(0,h)],[0xff4cbcec,0xffc3eff5,0xffffebac],[0,.57,1])))
    x=w*.72;y=h*.37
    f.disk(x,y,min(w,h)*.211,0x4afff7ce,0)
    f.disk(x,y,min(w,h)*.161,0xffffea94,0)
    for xx,yy,r in [(.04,.3,58),(.27,.43,43),(.96,.25,67),(.54,.36,42),(.15,.65,55),(.88,.6,48)]:
        px=xx*w;py=yy*h
        for dx,dy,dr in [(-1.4,0,.6),(-.5,-.25,1),(.5,.04,.71),(1.1,.2,.44)]:
            f.circle(px+dx*r,py+dy*r,r*dr,CLOUD)
        f.rect(px-2.4*r,py+.2*r,5*r,.49*r,CLOUD,16)
    ax=w*(.32 if not vert else .37);ay=h*.46
    f.trans(ax,ay,1.13 if vert else 1.06)
    f.poly([(-710,370),(-344,219),(-198,123),(-73,2),(-19,6),(38,-2),(78,2),(178,105),(290,181),(676,372)],0xff6f9cd6)
    f.poly([(-169,230),(-42,33),(0,20),(38,1),(78,2),(180,108),(456,350),(115,285)],0xff5585c7)
    f.poly([(-210,132),(-73,2),(-19,6),(38,-2),(78,2),(178,105),(234,147),(134,107),(174,173),(70,92),(76,130),(32,100),(4,159),(-18,107),(-123,191),(-84,113),(-169,164),(-121,99)],0xfff9f6fd)
    f.poly([(-105,40),(-19,6),(38,-2),(78,2),(52,39),(-12,31),(-89,74)],W)
    f.end()
    for j,color in enumerate([0xff529cc2,0xff4082a4,0xff265e80]):
        pts=[(x,h*(.78+.081*j)+28*sin(x/86+j)+14*sin(x/30-j)) for x in range(-10,w+31,30)]
        f.poly(pts+[(w,h),(0,h)],color)
    f.trans(w*.89,h*.76,.93 if not vert else .67)
    f.line(-77,230,0,0,0xff31577f,16)
    f.line(77,230,0,0,0xff31577f,16)
    for r in [134,127,89]:f.circle(0,0,r,0xff5b839a,4)
    for i in range(14):
        a=2*pi*i/14
        xx,yy=134*cos(a),134*sin(a)
        f.line(0,0,xx,yy,0xff5687a0,3)
        f.rect(xx-12,yy,24,25,0xffdb776a if i%2 else 0xffffc649,9)
    f.circle(0,0,12,0xffdf5842)
    f.end()
    return sk.Image.fromarray(f.buf)
