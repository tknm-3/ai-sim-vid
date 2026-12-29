"""Flat only: does the small lead survive a finer step and rotation?"""
from sim import C,run
from search import D,load,csvout,check
def diagnosis():
    check()
    leader=load(D/'selection.json')['winners']['evo_2903']['gene']
    rows=[]
    for factor in (1,2,4,8):
        for deg in (0,11,23,5,17,29):
            hz=C['hz']*factor
            evo=run(leader,deg,hz=hz)
            regular=run('dodecagon',deg,hz=hz)
            assert not evo['error'] and not regular['error']
            rows.append(dict(hz=hz,deg=deg,evo=evo['x'],dodecagon=regular['x'],difference=evo['x']-regular['x'],
                             evo_overlap=evo['penetration'],dodecagon_overlap=regular['penetration']))
        r=rows[-6:-3]
        print(hz,'mean diff (cm)',round(100*sum(z['difference'] for z in r)/3,3),'by angle',
              [round(100*z['difference'],2) for z in rows[-6:]],'max overlap mm',round(1000*max(max(z['evo_overlap'],z['dodecagon_overlap']) for z in r),3))
    csvout(D/'sensitivity.csv',rows)
if __name__=='__main__': diagnosis()
