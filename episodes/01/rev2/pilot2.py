from stage import *
def shot(t):
    f=Frame()
    f.c.drawImage(background(False),0,0)
    seq=['power','once','twice']
    j=min(2,int(t//5))
    sec=t-5*j
    race(f,seq[j],sec,1,tr(f,'試写    /    121° に挑戦','PILOT'))
    f.rect(0,910,1920,170,INK)
    for k,key in enumerate(seq):
        x=342+619*k
        f.box(x-270,934,538,122,SUN if j==k else W,18)
        f.word(x,995,label(f,key),65)
    return f
if __name__=='__main__':encode(B/'pilot2.mp4',15,shot)
