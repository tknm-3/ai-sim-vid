from search import *
from sim import run
from art import Frame,encode,race,B,np

def pilot():
    check()
    hist=list(read(D/'pilot_417.csv'))
    out=[]
    for g in (1,3,10):
        row=rank([r for r in hist if r['gen']==g])[0]
        state=run(row['gene'],11,record=True)['states']
        assert abs(state[-1,0,0]-row['x11'])<1e-8
        np.savez_compressed(D/f'pilot_{g}.npz',states=state)
        out.append(dict(label=f'第{g}世代',gene=row['gene'],id=row['id'],path=f'pilot_{g}.npz'))
    save(D/'pilot.json',out)
    items=[dict(r,states=np.load(D/r['path'])['states']) for r in load(D/'pilot.json')]
    def draw(t):
        f=Frame()
        text=('同じモーター。いちばん遠くへ行くのは？' if t<2 else
              'タイヤの白い目印と、地面の目盛りに注目。' if t<6 else
              '形が変わると、車体の揺れはどう変わる？' if t<10 else
              'この走りでは、第10世代がいちばん遠くへ。' if t<13 else
              '予備実験　｜　各世代の首位・取り付け角 11°')
        race(f,items,min(8,max(0,t-2)),'タイヤは、どう変わる？','試写',text,
             '×1' if 2<=t<10 else '停止')
        return f
    encode(B/'pilot.mp4',15,draw)
if __name__=='__main__':pilot()
