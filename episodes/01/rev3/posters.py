"""Two video title cards, rendered from the same photo and vehicle assets as the film."""
from shots import *
def title(lang,b):
    f=begin(False,lang=='en')
    if not b:
        p=photo(0)
        f.c.drawImageRect(p,sk.Rect.MakeXYWH(-100,-35,2244,1496),sk.SamplingOptions(sk.FilterMode.kLinear))
        f.trans(617,285,1,0)
        f.c.drawCircle(0,0,107,paint(INK,31))
        f.c.drawCircle(0,0,107,paint(SUN,20))
        f.end()
        # Direction marker to the actual 43 m crest.
        f.line(951,442,786,348,INK,63)
        f.line(951,442,786,348,SUN,40)
        f.filled([(709,306),(888,287),(826,446)],SUN,9)
        f.trans(646,857,1,-14)
        f.line(-350,0,352,0,INK,56)
        f.line(-350,0,352,0,CREAM,19)
        van(f,0,0,226,0,25,'dual')
        pizza_boxes(f,0,-1.32*226,226,1)
        f.end()
        f.sticker(1409,231,tr(f,'ここに','PIZZA'),865,177,CREAM,angle=-5)
        f.sticker(1422,512,tr(f,'ピザ!?','UP HERE?!'),876,202,SUN,angle=-5)
        f.word(1457,802,'43 m',212,W,f=1,border=21)
        f.word(33,1041,'Photo  •  Cesar I. Martins  /  CC BY 2.0  /  cropped',30,W,'l',border=9)
    else:
        f.rect(0,930,1920,150,0xff215670)
        f.trans(1432,621,1,-59)
        f.line(-1600,0,1542,0,INK,71)
        f.line(-1600,0,1542,0,W,19)
        van(f,0,0,312,0,88,'dual')
        pizza_boxes(f,0,-1.32*312,312,1)
        f.disk(-.78*312,.326*312,117,0x00000000,20,CRIMSON)
        f.end()
        f.sticker(449,253,tr(f,'タイヤを','TIRES'),816,155,CREAM,angle=-5)
        f.sticker(451,537,tr(f,'下に!?','BELOW?!'),800,178,SUN,angle=-5)
        f.word(468,822,tr(f,'AIの配達車','AI DELIVERY'),121,W,limit=804,border=22)
    f.save(B/f'tower-{lang}-{"B" if b else "A"}.png')
if __name__=='__main__':
    for lang in ['ja','en']:
        for b in (False,True):title(lang,b)
