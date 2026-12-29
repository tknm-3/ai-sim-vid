"""Original geometric animation assets for the 121-degree PIZZA RUN."""
import sys,math
from functools import lru_cache
from math import sin,cos,pi,radians,degrees
from summit import *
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
        self.H=1470 if vert else 930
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
@lru_cache(4)
def background(vert):
    f=Frame(vert)
    w,h=f.w,f.H
    f.c.clear(0xff387ba3)
    f.c.drawRect(sk.Rect.MakeWH(w,h),sk.Paint(Shader=sk.GradientShader.MakeLinear([(0,0),(0,h)],[0xff59c4ee,0xffb6ecff,0xffffebac],[0,.57,1])))
    x=w*.79;y=h*.33
    f.disk(x,y,min(w,h)*.211,0x4afff7ce,0)
    f.disk(x,y,min(w,h)*.161,0xffffea94,0)
    for xx,yy,r in [(.04,.3,58),(.27,.43,43),(.96,.25,67),(.54,.36,42),(.15,.65,55),(.88,.6,48)]:
        px=xx*w;py=yy*h
        for dx,dy,dr in [(-1.4,0,.6),(-.5,-.25,1),(.5,.04,.71),(1.1,.2,.44)]:
            f.circle(px+dx*r,py+dy*r,r*dr,CLOUD)
        f.rect(px-2.4*r,py+.2*r,5*r,.49*r,CLOUD,16)
    ax=w*(.27 if not vert else .22);ay=h*.48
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

SKYLINE=0xff326184
STEEL=0xff6a859d
LITE=0xffd6e8ef
CRIMSON=0xffee4337
GREEN=0xff007454
REDINK=0xffc72d39
MINT=0xff6df4ba
NEUTRAL=0xffe2e9ea
DRIVE=0xffffae27
CREAM=0xfffffbeb
CV=0xfffb6031
def tr(f,a,b):return b if f.en else a
def begin(v,en):
    f=Frame(v,en)
    f.c.drawImage(background(v),0,0)
    return f
def chevron(f,x,y,angle,z,color=SUN):
    f.trans(x,y,z,angle)
    f.filled([(-28,-30),(-1,-30),(31,0),(-1,30),(-28,30),(-3,0)],color,5)
    f.end()
def seal(f,x,y,r,ok):
    f.disk(x+3,y+5,r,INK,0)
    f.disk(x,y,r,GREEN if ok else REDINK,6)
    f.trans(x,y,r/50)
    if ok:f.poly([(-27,-2),(-8,18),(27,-21)],W,12,False)
    else:
        for i in (-1,1):f.line(-21,i*21,21,-i*21,W,12)
    f.end()
def badge(f,x,y,text,w,h,col=INK,fg=W,sz=47,align='c'):
    f.box(x-w/2,y-h/2,w,h,col,16,5)
    f.word(x,y-3,text,sz,fg,align,limit=w-32)
def top(f,head,meta='',bg=SUN):
    v=f.V
    height=99 if v else 83
    width=(666 if v else 785) if meta else (986 if v else 950)
    f.streak(25,23,width,height,INK)
    f.word(70,20+height/2,head,56 if v else 48,bg,'l',width-92)
    if meta:
        badge(f,width+50+(314 if v else 348)/2,height/2+23,meta,314 if v else 348,height-7,CREAM,INK,46 if v else 41)
def pizza_label(f,x,y,s):
    f.disk(x,y,.244*s,CREAM,.039*s)
    f.pizza(x,y+.014*s,s*.0037,-12)
def van(f,x,y,z,angle,spin,kind,lower=1):
    # x,y = center of the contact patch. One wheel pair on either side of the rail.
    f.trans(x,y,z,-angle)
    if kind!='plain':
        d=.326+(1-lower)*.99
        f.box(-.85,d-.11,1.70,.22,STEEL,.08,.046)
        for x0 in (-.78,.78):
            f.line(x0,-.15,x0,d,INK,.143)
            f.line(x0,-.15,x0,d,LITE,.063)
    f.box(-1.18,-1.27,2.36,.88,CV,.18,.063)
    f.box(-1.12,-1.32,2.24,.116,CREAM,.035,.037)
    # One flat window and two plain wheels. The detachable white stack is the only cargo.
    f.box(.48,-1.105,.548,.40,INK,.066,.023)
    f.rect(.55,-1.04,.369,.253,0xff95e6f5,.046)
    f.rect(1.033,-.631,.103,.11,SUN,.023)
    f.line(-.24,-.834,.02,-.834,CREAM,.061)
    for i in (-1,1):
        for below in (False,True):
            if below and kind=='plain':continue
            drive=not below or kind=='dual'
            rad=.29 if not below else .243
            f.trans(i*.78,(-.369 if not below else d),rad,spin if not below else -spin)
            f.disk(0,0,1,INK,.06)
            f.disk(0,0,.57,DRIVE if drive else LITE,0)
            f.line(0,0,0,-.76,W,.158)
            f.end()
    f.end()

def load_height(n):return .418 if n==1 else .174*n
def pizza_boxes(f,x,y,z,n=1,a=0):
    f.trans(x,y,z,-a)
    d=load_height(n)/n
    for i in range(n):
        cy=-d*(i+1)
        f.box(-.9,cy,1.8,d,CREAM,.032,.031)
        f.box(-.93,cy,1.86,.102 if n==1 else .067,CRIMSON,.023,.018)
    pizza_label(f,0,-d*n/2,1.10 if n==1 else 1.69)
    f.end()

def platform(f,x,y,z,confirmed=False):
    # Positioned at the height of the truck's flat loading deck.
    f.trans(x,y,z)
    for px in (-.65,.65):
        f.box(px-.08,.13,.16,2.04,STEEL,0,.046)
    f.line(-.66,.32,.69,2.11,INK,.095)
    f.line(.66,.32,-.69,2.11,INK,.095)
    f.box(-1.13,0,2.26,.28,MINT if confirmed else SUN,.046,.047)
    for j in range(8):
        f.poly([(-.95+.24*j,.03),(-.84+.24*j,.03),(-.96+.24*j,.25),(-1.07+.24*j,.25)],INK)
    f.end()
def target(f,x,y,z,t=0):
    f.trans(x,y,z)
    for j in (-1,1):
        f.line(j*.95,-.12,j*.95,-.46,INK,.045)
        f.line(j*.95,-.46,j*.68,-.46,INK,.045)
    f.end()
    chevron(f,x,y-z*(.43+.075*cos(7*t)),90,z*.0094,SUN)

def dock(f,n,progress,ok,t=0,empty=False,truck=True,kind='upper',offset=0.0):
    # The shelf and the box share exactly the same coordinates at progress=1.
    v=f.V
    z=164 if v else 220
    x=292 if v else 664
    bottom=1086 if v else 735
    sx=x+C['transfer_m']*z
    deck=bottom-1.32*z
    f.rect(0,bottom+.32*z,f.w,1.05*z,0xff6388a7)
    for ix in range(-1,10):
        xx=ix*.98*z
        f.line(xx,bottom+.21*z,xx+.95*z,bottom+1.06*z,0xffbad2dd,.082*z)
    f.rect(0,bottom+.17*z,f.w,.21*z,INK)
    f.rect(0,bottom+.17*z,f.w,.10*z,STEEL)
    f.line(0,bottom,x+1.30*z,bottom,INK,.187*z)
    f.line(0,bottom-.02*z,x+1.30*z,bottom-.02*z,LITE,.048*z)
    platform(f,sx,deck,z,ok)
    if truck:van(f,x-offset*z,bottom,z,0,-offset*190,kind)
    if progress<.01 and truck:
        target(f,sx,deck,z,t)
    if not empty:pizza_boxes(f,x-offset*z+(C["transfer_m"]+offset)*progress*z,deck,z,n)
    if ok:
        seal(f,sx+z*1.24,deck-z*.41,61 if v else 74,True)
    elif not truck:
        seal(f,x,deck+.14*z,89,False)
    if .03<progress<.98:
        f.line(x-.86*z,deck-.08*z,x+(C['transfer_m']*progress-.91)*z,deck-.08*z,INK,12)
    badge(f,sx,deck+.437*z,tr(f,'受け取り台','SHELF'),z*2.27,.42*z, MINT if ok else SUN,INK,50)
