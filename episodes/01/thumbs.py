"""Original thumbnails made entirely from the measured support polygons."""
from edit import *
from panels import ring
def thumbs():
    f=Frame()
    f.c.clear(INK)
    f.poly([(0,0),(1140,0),(820,1080),(0,1080)],0xff14385a)
    for i in range(-300,2400,86):
        f.line(i,0,i-325,1080,0x0fffffff,4)
    for i in range(4):
        f.poly([(104+i*49,70),(136+i*49,70),(120+i*49,112),(88+i*49,112)],YELLOW)
    f.txt(335,89,'AI 発明実験室    /    01',45,WHITE,'l')
    f.c.save()
    f.c.skew(-.075,0)
    f.txt(971,254,'どっちが速い？',186,WHITE)
    f.c.restore()
    for j,(key,color,name) in enumerate([('circle',BLUE,'真円'),('replay',ORANGE,'変形タイヤ')]):
        x=488+961*j
        g=motion(key)['gene']
        f.wheel(x,674,258,g,.47 if not j else -.3,color,WHITE)
        f.rect(x-204,951,408,93,YELLOW,8)
        f.txt(x,997,name,60)
    f.circle(960,664,104,YELLOW)
    f.txt(960,664,'VS',92,INK,f=1)
    f.save(B/'thumbnail-A.png')

    f=Frame()
    for x in range(0,1921,78):f.line(x,0,x,1080,0xffe1e4dc,2)
    for y in range(0,1081,78):f.line(0,y,1920,y,0xffe1e4dc,2)
    f.rect(95,93,675,96,INK,5)
    f.txt(432,140,'AI にタイヤを任せたら',52,YELLOW)
    f.txt(100,381,'丸に',251,INK,'l')
    f.txt(93,654,'なる？',240,INK,'l')
    f.rect(102,854,692,14,INK)
    f.rect(102,854,346,14,ORANGE)
    f.txt(98,936,'初代',71,GREY,'l')
    f.txt(312,938,'→',73,INK)
    f.txt(406,936,'100 世代',71,RUST,'l')
    x,y,r=1383,552,435
    f.circle(x,y,r,WHITE)
    f.circle(x,y,r,LIN,5)
    for i in range(12):
        a=i*pi/6
        f.line(x,y,x+r*cos(a),y+r*sin(a),LIN,5)
    ring(f,x,y,r,motion('last')['gene'],ORANGE,34)
    ring(f,x,y,r,motion('first')['gene'],GREY,24)
    f.circle(x,y,78,INK)
    f.circle(x,y,38,WHITE)
    f.save(B/'thumbnail-B.png')
if __name__=='__main__':thumbs()
