from shots import *
from cut import orders
from encode import write
from PIL import Image
def picture(key,t,d,v,en,last=False):
    f=begin(v,en)
    u=t/d
    if key=='hook':actual(f,1,u)
    elif key in ['high','hook8']:
        if t<1.58:actual(f,0,t/1.58)
        else:blueprint(f,(t-1.58)*1.22)
    elif key in ['rule','only','retort']:rule(f,key,t)
    elif key in ['plain','extra']:
        stall=OUT[key]['stall_s']
        rate=3 if key=='plain' else 4
        cut=stall/rate
        exterior(f,key,t*rate if t<cut else stall+(t-cut),rate if t<cut else 1)
    elif key in ['miss','fail']:result(f,'plain' if key=='miss' else 'extra',0)
    elif key in ['idea','grip','idle','onebet','pick','share','half']:mech(f,key,t,u)
    elif key=='single':exterior(f,key,min(15.12,t*4),4)
    elif key in ['unload','unload8']:arrival(f,'single' if key=='unload' else 'ai',t)
    elif key in ['ok','ok8']:
        k='single' if key=='ok' else 'ai'
        result(f,k,OUT[k]['end_s'])
    elif key in ['order','group']:stack(f,t,key)
    else:
        from showdown import ai_edit
        ai_edit(f,key,t,d)
    role,ja,eng,_=lines[key]
    foot(f,eng if en else ja,role,key in ('ok','ok8','me','ouch','joke','half','retort','miss','fail','group','tie'),last)
    return f
def render(title,stills=False):
    name,lang=title.split('-')
    v=name!='summit';en=lang=='en'
    cuts=json.loads((B/f'{title}.json').read_text())
    def get(shot,t):
        return picture(shot['key'],t,shot['frames']/FPS,v,en,shot==cuts[-1])
    if stills:
        for i,shot in enumerate(cuts):
            d=shot['frames']/FPS
            q=get(shot,d*.7)
            im=Image.fromarray(q.buf).convert('RGB')
            im.thumbnail((306,544) if v else (450,254))
            im.save(B/f'{title}-{i:02}.jpg',quality=94)
        return
    def draw(i):
        shot=next(x for x in reversed(cuts) if i>=round(x['at']*FPS))
        return get(shot,i/FPS-shot['at'])
    write(title,sum(x['frames'] for x in cuts),draw,v)
if __name__=='__main__':
    for title in [i for i in sys.argv[1:] if i!='--still'] or [f'{n}-{l}' for n in orders for l in ['ja','en']]:
        render(title,'--still' in sys.argv)
