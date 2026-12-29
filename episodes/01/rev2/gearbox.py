"""Point mass, unilateral contact in a vertical plane. SI. Geometry deliberately idealized."""
from pathlib import Path
import csv,hashlib,json,math,time
import numpy as np
from math import radians,degrees,cos,sin
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
D.mkdir(exist_ok=True)
C=json.loads((ROOT/'race.json').read_text())
R=C['R_m']
GOAL=radians(C['goal_deg'])
G=C['g']
MU=C['mu']
ROLL=C['rr']
K=4*C['motor_peak_W']/C['model_kg']
L=C['approach_m']
LO,HI=C['free_mps']
HZ=C['hz']
def sig():
    return hashlib.sha256((ROOT/'race.json').read_bytes()+Path(__file__).read_bytes()).hexdigest()
def save(file,data):
    x=D/file
    tmp=x.with_suffix('.temp')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    tmp.replace(x)
def load(file):
    return json.loads((D/file).read_text())
def table(name,rows):
    with (D/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def drive(up,down,length=L,hz=HZ,record=False):
    """N/m = v²/R + g cos θ on the arc. Only positive N can transmit traction."""
    dt=1/hz
    s=-length
    v=0.
    now=0
    shifts=round(up*hz),round(down*hz)
    hist=[]
    status='timeout'
    for i in range(6*hz):
        a=max(0.,s/R)
        n=(v*v/R if s>=0 else 0.)+G*cos(a)
        gear=int(shifts[0]<=i<shifts[1])
        free=HI if gear else LO
        acc=min(MU*max(n,0),K/free*max(0.,1-v/free))-ROLL*max(n,0)-G*sin(a)
        now=i*dt
        if record:
            x,y=(R*sin(a),R*(1-cos(a))) if s>=0 else (s,0.)
            hist.append([now,x,y,a,s,v,n,gear+1,acc,1])
        if n<0 or a>=GOAL or (i and v<=0):
            status='clear' if a>=GOAL and n>=0 else 'off' if n<0 else 'stall'
            break
        s+=v*dt+.5*acc*dt**2
        v+=acc*dt
    assert status!='timeout'
    out=dict(up_s=up,down_s=down,status=status,angle_deg=min(121.,degrees(a)),time_s=now,speed=v,contact_acc=n)
    if record and status=='off':
        # Free flight after release. Stop before another contact. Nothing exerts a pulling force.
        x0,y0=hist[-1][1:3]
        for j in range(1,2*hz):
            tau=j*dt
            xx=x0+v*cos(a)*tau
            yy=y0+v*sin(a)*tau-.5*G*tau**2
            if yy<0 or (xx>0 and xx**2+(yy-R)**2>R**2+.0001 and tau>.035):break
            hist.append([now+tau,xx,yy,a,s+v*tau,v,0,gear+1,0,0])
    if record:return out,np.asarray(hist)
    return out
def score(trial):
    return trial['angle_deg'],trial['speed'] if trial['status']=='clear' else 0
def lock():
    if (D/'lock.json').is_file():
        x=load('lock.json')
        assert x['signature']==sig()
        return x
    start=time.perf_counter()
    def grid(key):
        a,b=C[key]
        return np.linspace(a,b,round((b-a)/C['grid_s'])+1).round(4).tolist()
    singles=[drive(t,9) for t in grid('up_window_s')]
    doubles=[drive(t,u) for t in grid('up_window_s') for u in grid('down_window_s')]
    table('single.csv',singles)
    table('double.csv',doubles)
    choices=dict(C['manual'])
    for name,rows in [('once',singles),('twice',doubles)]:
        w=max(rows,key=score)
        choices[name]=[w['up_s'],w['down_s']]
    x=dict(signature=sig(),winners=choices,counts=[len(singles),len(doubles)],cleared=[sum(x['status']=='clear' for x in rows) for rows in [singles,doubles]],elapsed=time.perf_counter()-start)
    save('lock.json',x)
    return x

def evaluate():
    f=lock()
    print(f)
    if (D/'outcomes.json').exists():return load('outcomes.json')
    check=[]
    found={}
    for name,shifts in f['winners'].items():
        for hz in (HZ,*C['rescan_hz']):
            r=drive(*shifts,hz=hz)
            check.append(dict(name=name,hz=hz,**r))
        result,m=drive(*shifts,record=True)
        np.savez_compressed(D/(name+'.npz'),states=m)
        found[name]=result
        print(name,result,'stored to',m[-1,0])
    table('stable.csv',check)
    for name,shifts in f['winners'].items():
        trial=D/f'blind_{name}.npz'
        if trial.is_file():
            with np.load(trial) as z:result=json.loads(str(z['result']))
        else:
            result,m=drive(*shifts,length=C['test_approach_m'],record=True)
            np.savez_compressed(trial,states=m,result=json.dumps(result))
        found['blind_'+name]=result
        print('blind_'+name,result)
    save('outcomes.json',found)
    return found
if __name__=='__main__':evaluate()
