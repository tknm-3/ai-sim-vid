"""Longitudinal simulation with a sign-changing rail curvature, grip and a dock interlock."""
from pathlib import Path
import csv, math, hashlib, json, sys, time
from math import sin,cos,pi,radians as rad,degrees as deg
import numpy as np
ROOT=Path(__file__).resolve().parent
B=ROOT/'build'
D=ROOT/'data'
for d in (B,D):d.mkdir(exist_ok=True)
C=json.loads((ROOT/'spec.json').read_text())
HZ=C['hz']
H=C['height_m']
G=C['g']
goal=rad(C['angle_deg'])
a1=rad(C['shoulder_deg'])
r1,r2,r3,r4,r5=C['radii_m']
arcs=[]
s=0.
x,y,theta=0.,C['base_m'],0.
def add(ds,k=0):
    global s,x,y,theta
    assert ds>0
    arcs.append((s,s+ds,x,y,theta,k))
    b=theta+ds*k
    x+=(sin(b)-sin(theta))/k if k else ds*cos(theta)
    y+=(cos(theta)-cos(b))/k if k else ds*sin(theta)
    s+=ds;theta=b
add(r1*pi/2,1/r1)
add(r2*(goal-pi/2),1/r2)
add(C['counter_slope_m'])
add(r3*(goal-pi/2),-1/r3)
add(r4*(pi/2-a1),-1/r4)
add((H-y-r5*(1-cos(a1)))/sin(a1))
add(r5*a1,-1/r5)
TOP=s
X=x
assert abs(y-H)<1.e-10 and abs(theta)<1.e-10
STOP=TOP+C['dock_stop_m']
SHELF=X+C['dock_stop_m']+C['transfer_m']
def route(s):
    if s<0:return s,C['base_m'],0.,0.
    if s>=TOP:return X+s-TOP,H,0.,0.
    for a,b,x,y,u,k in arcs:
        if s<b:
            d=s-a;v=u+d*k
            if k:return x+(sin(v)-sin(u))/k,y+(cos(u)-cos(v))/k,v,k
            return x+d*cos(u),y+d*sin(u),u,0.
def signature():
    return hashlib.sha256((ROOT/'spec.json').read_bytes()+Path(__file__).read_bytes()).hexdigest()
def load(f):return json.loads((D/f).read_text())
def save(f,obj):
    tmp=(D/f).with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    tmp.replace(D/f)
def table(name,rows):
    with (D/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
# Per frame: seconds, distance, x, y, tangent, speed, top load, bottom load, motor force,
# box transfer fraction, confirmed on shelf, trip ended in failure.
def simulate(mode,press,pizzas,hz=HZ,record=False):
    mass=C['mass_kg']+pizzas*C['per_pizza_kg']
    v=0.;s=-C['approach_m'];dt=1/hz;peak=C['base_m'];limit=C['limiter_mps']
    fail=stop=dock=None;state='running';path=[]
    for frame in range(60*hz):
        t=frame/hz
        x,y,a,k=route(s)
        peak=max(peak,y)
        net=mass*(G*cos(a)+v*v*k)
        bottom=press if mode!='plain' else 0.
        upper=net+bottom
        if upper<0 and fail is None:
            fail=t;state='lost_contact'
        drag=C['rr']*(max(0,upper)+bottom)
        available=C['mu']*(max(0,upper)+(bottom if mode=='dual' else 0))
        effort=min(available,C['total_force_N'])
        box=0.;received=0
        if fail is not None:
            # Power cut after stall. Only the first portion of the rollback is shown.
            effort=0.;acc=-G*sin(a)+drag/mass
        elif s>=STOP-1e-9:
            if stop is None:stop=t
            s=STOP;v=0.;acc=0.;effort=0.
            u=min(1.,max(0.,(t-stop-C['rest_s'])/C['transfer_s']))
            box=u*u*(3-2*u)
            if u>=1 and dock is None:dock=t
            if dock is not None and t-dock+1e-9>=C['confirm_s']:
                received=1;state='delivered'
        elif s>=TOP:
            # Straight horizontal docking spur, controller braking at constant deceleration.
            acc=-v*v/(2*(STOP-s))
            effort=mass*acc+drag
            assert -effort<=available+1.e-6
        else:
            acc=(effort-drag)/mass-G*sin(a)
            if v+acc*dt>limit:
                acc=(limit-v)/dt;effort=mass*(acc+G*sin(a))+drag
        if record:path.append((t,s,x,y,a,v,upper,bottom,effort,box,received,int(fail is not None)))
        if received or (fail is not None and (state=='lost_contact' or t-fail>=1.42 or s<0)):break
        if fail is None and s<TOP and v+acc*dt<=0:
            fail=(frame+1)/hz;state='stalled';v=0.;continue
        if s>=TOP and stop is None and v+acc*dt<=0:
            s=STOP;v=0.
        else:
            s+=v*dt+.5*acc*dt*dt;v+=acc*dt
    assert state!='running'
    out=dict(mode=mode,lower_N=press,pizzas=pizzas,mass_kg=mass,hz=hz,status=state,peak_m=peak,
             stall_s=fail,stop_s=stop,box_on_shelf_s=dock,end_s=t)
    return (out,np.asarray(path)) if record else out

def training():
    sig=signature()
    if (D/'lock.json').is_file():
        v=load('lock.json');assert v['signature']==sig;return v
    start=time.perf_counter()
    startp,endp,step=C['pinch_grid_N']
    trials=[simulate('upper',p,C['load']) for p in range(startp,endp+1,step)]
    table('training.csv',trials)
    pressure=min(x['lower_N'] for x in trials if x['status']=='delivered')
    v=dict(signature=sig,pressure=pressure,load=C['load'],test=C['holdout'],elapsed=time.perf_counter()-start)
    save('lock.json',v);return v
def evaluate():
    f=training()
    if (D/'results.json').is_file():return load('results.json')
    result={};checks=[]
    for key,mode in [('plain','plain'),('single','upper'),('both','dual'),('extra','upper'),('rescue','dual')]:
        unseen=key in ('extra','rescue')
        p=f['pressure'] if mode!='plain' else 0.
        n=f['test'] if unseen else f['load']
        name=D/(key+'.npz')
        if name.exists():
            with np.load(name) as z:
                assert str(z['signature'])==f['signature']
                row=json.loads(str(z['result']))
        else:
            row,m=simulate(mode,p,n,record=True)
            tmp=name.with_suffix('.temp.npz')
            np.savez_compressed(tmp,states=m,result=json.dumps(row),signature=f['signature'])
            tmp.replace(name)
        result[key]=row
        if not unseen:checks.extend([row]+[simulate(mode,p,n,h) for h in C['other_hz']])
    table('stability.csv',checks);table('results.csv',[dict(key=k,**row) for k,row in result.items()])
    save('results.json',result)
    return result
if __name__=='__main__':
    print('geometry',X,TOP,SHELF)
    print(training())
    if '--train' not in sys.argv:print(json.dumps(evaluate(),indent=1))
