"""Original explainer plates. Data in charts comes from the same search as the replays."""
from edit import *
from search import read
import itertools

@lru_cache(1)
def curves():
    with (D/'generations.csv').open() as fp:
        return [r for r in csv.DictReader(fp) if int(r['seed'])==seed and r['method']=='evo']
@lru_cache(1)
def start_shapes():
    return [i for k in C['seeds'] for i in itertools.islice(read(D/f'evo_{k}.csv'),64)]
def table(f,heads,rows,med,left=82,w=1115,highlight=0):
    n=len(heads)
    positions=[left+w*.106]+[left+w*(.21+.79*(i+.5)/(n-1)) for i in range(n-1)]
    siz=50 if n==3 else 44
    for j,vals in enumerate([heads,*rows,['中央値',*med]]):
        y=230+j*95
        box=INK if not j else YELLOW if j==highlight else 0xffdce3e4 if j==6 else WHITE if j%2 else 0xffeaece7
        f.rect(left,y-44,w,89,box,6)
        for i,(x,text) in enumerate(zip(positions,vals)):
            col=WHITE if not j else (RUST if i==1 else INK)
            f.txt(x,y,text,siz if i and j else 42,col,f=1 if i and j else 0,limit=w*(.18 if not i else .74/(n-1)))
def arrow(f,x,y,b,col=INK):
    f.line(x,y,b-27,y,col,12)
    f.poly([(b-42,y-32),(b,y),(b-42,y+32)],col)
def ring(f,x,y,r,g,col,w):
    f.poly([(x+a/R*r,y-b/R*r) for a,b in outline(g)],col,w)
def draw_rays(f,x,y,r,g,t,col=ORANGE,final=True):
    f.circle(x,y,r,GREY,3)
    for i,v in enumerate(g):
        a=i*pi/6
        m=v/max(g)*r*ease((t-.085*i)/.65)
        X=x+m*cos(a)
        Y=y-m*sin(a)
        f.line(x,y,X,Y,INK,6)
        f.circle(X,Y,13,col)
        f.circle(X,Y,13,INK,3)
    if final and t>=1.7:ring(f,x,y,r,g,col,12)
    f.circle(x,y,22,INK)
    f.circle(x,y,10,WHITE)
def stack(f,x,y,name,value,col=INK):
    f.txt(x,y,name,46,GREY)
    f.txt(x,y+92,value,64,col,limit=660)
def panel(f,k,t,u,cue,cap):
    cast=s['cast']
    if k=='fixed':
        f.header('どこからが、コンピューターの仕事？','02','固定する部品',u)
        g=motion('first')['gene']
        p=poses(motion('first'),0)
        f.car(p,940,764,527,g,ORANGE)
        f.line(960,433,960,286,GREY,4)
        f.txt(960,230,'車体  4 kg',55)
        f.line(541,628,335,736,GREY,4)
        f.txt(302,801,'軸とモーター',52)
        f.line(1452,632,1620,732,RUST,4)
        f.txt(1587,801,'輪郭だけを探索',52,RUST)
    elif k=='radii':
        f.header('12本の長さで、形を決める','02','前後輪は同じ形',u)
        g=cast['first']['gene']
        draw_rays(f,513,525,304,g,t,final=cue>0)
        if cue:
            arrow(f,878,523,1052)
            f.wheel(1436,525,306,g,0,ORANGE)
        else:
            stack(f,1390,332,'軸から等間隔に','30° × 12')
            stack(f,1390,578,'最も長い半径','40 cm',RUST)
    elif k=='prior':
        f.header('12本、ぜんぶ同じ長さなら？','02','輪郭の限界',u)
        g=[1]*12
        draw_rays(f,478,466,237,g,t,BLUE)
        f.txt(478,806,'正十二角形',59,NAVY)
        f.wheel(1408,466,237,'circle',0,BLUE)
        f.txt(1408,806,'真円は探索の外',59,NAVY)
        f.txt(946,473,'≠',117)
    elif k=='initial':
        f.header('最初から、どのくらい丸い？','02','初期 64台 × 5回',u)
        records=start_shapes()
        for i,a in enumerate(records[:int(320*ease(t/2.4))]):
            x=103+(i%20)*52
            y=219+(i//20)*41
            f.wheel(x,y,18,a['gene'],0,ORANGE,icon=True)
        v=q['initial_c']
        stack(f,1502,264,'初代の円形度・中央値',f"{v['median']:.3f}",RUST)
        stack(f,1502,506,'範囲',f"{v['min']:.3f} – {v['max']:.3f}")
        f.txt(1505,767,'0.95 以上は 0 台',45,GREY)
    elif k=='child':
        f.header('親から子へ、長さを少し変える','03','実際の親子',u)
        for i,lab in enumerate(['parent','child']):
            a=cast[lab]
            x=466+990*i
            draw_rays(f,x,463,246,a['gene'],t-.5*i)
            if i==1 and t>2.4:
                for j,(v,w) in enumerate(zip(a['gene'],cast['parent']['gene'])):
                    if v!=w:
                        f.circle(x+246*v/max(a['gene'])*cos(j*pi/6),463-246*v/max(a['gene'])*sin(j*pi/6),26,RUST,6)
            f.txt(x,796,('親  /  初代' if i==0 else '子  /  第2世代')+('     '+num(a['score'])+' m' if u>.75 else ''),52)
        arrow(f,825,468,1080)
    elif k=='rules':
        f.header('採点は、8秒間の前進距離だけ','03','平地で選抜',u)
        f.txt(960,226,'半径は最大 40 cm    /    1輪 0.65 kg    /    トルク上限 3.3 N·m',44,GREY)
        for i,deg in enumerate(C['angles_deg']):
            x=409+550*i
            f.wheel(x,485,170,cast['first']['gene'],deg*pi/180,ORANGE)
            f.txt(x,707,f'{deg}°',61,f=1)
        f.txt(960,832,'3つの角度の平均で決める',56,RUST)
    elif k=='evo':
        items=[caritem(a,l) for a,l in [('first','初代'),('mid','50世代'),('last','100世代')]]
        race(f,items,t,'各世代の首位が対決   /   11°','03',cap,'×1   試行4')
    elif k=='replay':
        sec=t/8
        a=motion('replay')
        p=poses(a,sec)
        f.header('初代で落選   /   タイヤが跳ねる瞬間','03',f'{sec:.2f} s    ×0.125',sec/8)
        f.road(721,812,593,(45,180,1875,895))
        f.car(p,721,812,593,a['gene'],ORANGE)
        f.txt(93,236,f'試行4    /    ID 55     /    {p[0,0]:.2f} m',41,GREY,'l')
    elif k=='progress':
        f.header('100世代で、どこまで伸びた？','03','試行4   /   3角平均',u)
        x0=205;w=1205
        def y(m):return 785-m*27.5
        for j in range(0,21,5):
            f.line(x0,y(j),x0+w,y(j),LIN,3)
            f.txt(x0-33,y(j),f'{j} m',38,GREY,'r',1)
        for j in [1,25,50,75,100]:
            X=x0+(j-1)/99*w
            f.txt(X,846,f'{j}',40,GREY,f=1)
        f.txt(1570,845,'世代',38,GREY)
        count=2+int(98*ease(t/4.8))
        for key,col,lab,h in [('best',RUST,'世代の最高',382),('median',INK,'集団中央値',625)]:
            pts=[(x0+i/99*w,y(float(a[key]))) for i,a in enumerate(curves()[:count])]
            f.poly(pts,col,8,False)
            f.circle(*pts[-1],13,col)
            f.txt(1650,h-39,lab,45,col)
            f.txt(1650,h+41,f"{float(curves()[count-1][key]):.2f} m",52,col,f=1)
        f.txt(1650,240,f'第{count}世代',44,GREY)
    elif k in ('overlay','conclusion'):
        f.header('同じ軸で重ねてみる' if k=='overlay' else '距離を競うと、丸に近づいた','04' if k=='overlay' else '07','試行4   /   各世代首位',u)
        f.circle(502,520,300,LIN,4)
        for i in range(12):
            f.line(502,520,502+300*cos(i*pi/6),520+300*sin(i*pi/6),LIN,2)
        f.circle(502,520,20,INK)
        for j,(x,lab,col) in enumerate([('first','初代',GREY),('last','100世代',RUST)]):
            if j and k=='overlay' and t<1.55:continue
            a=cast[x]
            ring(f,502,520,300,a['gene'],col,13)
            f.line(986,353+j*236,1070,353+j*236,col,14)
            f.txt(1115,353+j*236,lab,57,col,'l')
            f.txt(1810,353+j*236,f"{a['circularity']:.3f}",76,col,'r',1)
        f.txt(1405,227,'円形度  /  真円は 1',43,GREY)
        f.txt(1395,801,'円形度 ＝ 4π × 面積 ÷ 周長²',48)
    elif k=='roundness':
        f.header('首位の円形度   /   5回の変化','04','初代 → 100世代',u)
        rows=[[str(i['trial']),f"{i['c_initial_winner']:.3f}",f"{i['c_final_winner']:.3f}"] for i in q['trials']]
        table(f,['試行','初代','100世代'],rows,[f"{stats[x]['median']:.3f}" for x in ('c_initial_winner','c_final_winner')],w=935,highlight=4)
        stack(f,1455,250,'100世代の範囲','0.963 – 0.977',RUST)
        stack(f,1455,515,'軸からの距離のばらつき','38.5 → 14.0 mm',RUST)
        f.txt(1455,765,'標準偏差の中央値',45,GREY)
    elif k=='final':
        race(f,[caritem('circle'),caritem('dodecagon'),caritem('last','100世代')],t,'平地決勝  /  試行4・初期角11°','05',cap)
    elif k=='reference':
        f.header('平地の結果   /   3角度の平均','05','進化は試行4',u)
        for j,(x,name) in enumerate([('circle','真円 〈参考〉'),('dodecagon','正十二角形'),(ev,'進化  100世代')]):
            y=300+j*224
            val=vehicles[x]['flat']
            col=BLUE if j<2 else ORANGE
            f.wheel(157,y,77,motion(x)['gene'],0,col)
            f.txt(302,y,name,52,INK,'l')
            f.rect(730,y-33,802,66,LIN)
            f.rect(730,y-33,802*ease(t/1.45)*val/25,66,col)
            f.txt(1841,y,f'{val:.2f} m',63,INK,'r',1)
    elif k=='budget':
        f.header('同じ数だけ、くじを引いたら？','05','各方式・1試行',u)
        for j,name in enumerate(['親を選ぶ進化','毎回ランダム']):
            x=473+j*955
            f.txt(x,270,name,60)
            for i in range(16):
                g=start_shapes()[i+16*j]['gene']
                f.wheel(x+(i%8-3.5)*96,423+112*(i//8),40,g,0,ORANGE if not j else 0xffa4b3bd,icon=True)
            f.txt(x,696,'64 台 × 100 世代' if not j else '6,400 台を独立に生成',53)
            f.txt(x,800,'19,200 走',60,RUST)
        f.line(960,226,960,837,LIN,3)
    elif k=='scores':
        f.header('各試行の最高記録  /  平地・m','05','3角度の平均',u)
        rows=[[str(r['trial']),num(r['evo']),num(r['random'])] for r in q['trials']]
        table(f,['試行','進化','ランダム'],rows,['16.96','11.70'],w=981,highlight=2 if cue else 0)
        if not cue:
            stack(f,1473,275,'進化の範囲','16.39 – 19.54',RUST)
            stack(f,1473,578,'ランダムの範囲','11.40 – 13.24')
        else:
            stack(f,1473,260,'正十二角形','19.48 m',NAVY)
            stack(f,1473,559,'試行2の進化案との差','約 6 cm',RUST)
    elif k=='stability':
        f.header('計算を細かくすると、逆転した','05','試行2・平地',u)
        for j,(head,key) in enumerate([('1 / 180 秒','flat'),('1 / 360 秒','half'),('1 / 720 秒','quarter')]):
            x=393+565*j
            if j==cue:f.rect(x-255,207,510,553,WHITE,22)
            f.txt(x,287,head,53)
            a,b=(vehicles[i][key] for i in ('evo_2903','dodecagon'))
            for ix,(name,val,col) in enumerate([('進化案',a,RUST),('正十二角形',b,NAVY)]):
                f.txt(x-225,410+ix*98,name,40,col,'l')
                f.txt(x+223,410+ix*98,f'{val:.2f} m',45,col,'r',1)
            f.txt(x,662,f'{100*(a-b):+.1f} cm',69,RUST if a>b else NAVY,f=1)
        f.txt(960,832,'最初の計算では、23°のときだけ進化案がリード',46,GREY)
    elif k=='end':
        f.header('次回   /   何本脚がいちばん速い？','02','坂道で勝負',u)
        for j,n in enumerate([2,4,6]):
            x=393+565*j
            f.rect(x-177,361,354,85,INK,25)
            f.circle(x+119,403,15,YELLOW)
            for i in range(n):
                cx=x-138+276*i/(n-1)
                sign=-1 if cx<x else 1
                f.poly([(cx,441),(cx+sign*44,523),(cx,629)],BLUE if j!=1 else RUST,18,False)
                f.circle(cx+sign*44,523,17,INK)
                f.line(cx-17,629,cx+17,629,INK,15)
            f.txt(x,732,f'{n} 本',67)
        f.txt(960,853,'ナレーション　VOICEVOX:四国めたん',38,GREY)
    else:raise KeyError(k)
