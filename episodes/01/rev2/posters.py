"""16:9 original cover artwork. The truck direction comes from a recorded climb."""
from movie import gear
from stage import *

def cover(lang,b):
    f=Frame(False,lang=='en')
    f.c.drawImage(background(False),0,0)
    r=sample('twice',1.975 if b else 2.225)
    z=294 if not b else 228
    x=1590-z*r[1];y=(540 if not b else 626)+z*r[2]
    for i in range(22):
        a=i*pi/11
        if sin(a)<-.94:continue
        r1=478+(i*77)%154
        f.poly([(1333+cos(a)*r1,524+sin(a)*r1),
                (1333+cos(a-.023)*1800,524+sin(a-.023)*1800),
                (1333+cos(a+.023)*1800,524+sin(a+.023)*1800)],0x99ffffff)
    track(f,x,y,z,6,False)
    path_progress(f,x,y,z,r)
    f.van(1590-27*sin(r[3]),y-z*r[2]-27*cos(r[3]),738,degrees(r[3]),degrees(r[4]/.302),OR,t=r[0])
    if b:
        f.sticker(478,169,'121°',706,145,SUN,angle=-5)
        gear(f,245,509,178,2,AZ,-14)
        gear(f,778,509,178,1,OR,19)
        f.word(512,503,'→',199,SUN,f=1,border=25)
        f.word(525,825,tr(f,'ここで戻す？','SHIFT DOWN?'),181,W,limit=977,border=29)
    else:
        f.trans(513,294,1,-7)
        f.word(10,22,'121°',409,INK,f=1,limit=962,border=33)
        f.word(0,0,'121°',409,SUN,f=1,limit=962,border=24)
        f.end()
        f.sticker(491,638,tr(f,'ここに','PIZZA'),819,147,PAPER,angle=-5)
        f.sticker(538,862,tr(f,'ピザ配達？','UP HERE?!'),989,154,OR,W,angle=-5)
        f.pizza(972,559,2.19,-21)
    f.save(B/('cover-'+lang+'-'+('B' if b else 'A')+'.png'))
if __name__=='__main__':
    for lang in ('ja','en'):
        for b in (False,True):cover(lang,b)
