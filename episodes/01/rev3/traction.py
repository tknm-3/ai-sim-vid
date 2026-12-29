"""A contextual bandit trained on individual tractive-force observations. No course or delivery in training."""
from summit import *
SEEDS=[23,41,57,102,314]
N=100_000
LIMITS=list(range(210,89,-5))
ACTIONS=np.arange(11)*.1
PRESS=120
def observe(upper):return min(31,int(max(0,upper)//10))
def train(seed):
    # Context = top contact load in 10 N bins. Actions = lower fraction in 10% steps.
    # Explore random actions at random contact loads. Reward is usable traction,
    # with a small penalty for unequal use of the two traction reserves in a tie.
    rng=np.random.default_rng(seed)
    upper=rng.uniform(0,320,N)
    total=rng.uniform(90,210,N)
    a=rng.integers(0,11,N);frac=ACTIONS[a]
    top=np.minimum(upper,total*(1-frac))
    below=np.minimum(PRESS,total*frac)
    reward=(top+below)/total-.025*np.abs(top/upper-below/PRESS)
    idx=(upper//10).astype('i')*11+a
    count=np.bincount(idx,minlength=352)
    assert count.min()>0
    value=np.bincount(idx,weights=reward,minlength=352)/count
    v=value.reshape(32,11)
    return v.argmax(axis=1).tolist(),v
def sign():
    return hashlib.sha256((signature()+Path(__file__).read_text()).encode()).hexdigest()
def fit():
    name='policies.json'
    if (D/name).is_file():
        o=load(name);assert o['signature']==sign();return o
    assert load('lock.json')['pressure']==PRESS
    policies={}; detail=[]
    for seed in SEEDS:
        policy,q=train(seed)
        policies[str(seed)]=policy
        for i,r in enumerate(q):
            detail.append(dict(seed=seed,low_N=i*10,bottom_pct=policy[i]*10,**{f'reward_{j*10}':float(v) for j,v in enumerate(r)}))
    table('qvalues.csv',detail)
    out=dict(signature=sign(),policies=policies,display_seed=SEEDS[0],samples_per_seed=N,limits=LIMITS,
        display='Show the smallest tested force that delivers for seed 23. Also report all constant splits.')
    save(name,out);return out
def run(limit,pol,hz=HZ,record=False):
    n=C['holdout']
    mass=C['mass_kg']+n*C['per_pizza_kg']
    speed=C['limiter_mps']
    dt=1/hz
    s=-C['approach_m'];peak=1.;v=0.;path=[];fail=stop=dock=None
    status='running'
    for j in range(45*hz):
        t=j*dt
        x,y,a,k=route(s)
        peak=max(peak,y)
        upper=PRESS+mass*(G*cos(a)+v*v*k)
        # Only record the first segment of rollback while upper contact is still valid.
        if upper<0 and fail is not None:break
        assert upper>=0
        drag=C['rr']*(upper+PRESS)
        share=pol[observe(upper)]/10
        # Lost grip clips each wheel's contribution independently. Never reallocate slip for free.
        traction=min(limit*(1-share),upper*C['mu'])+min(limit*share,PRESS*C['mu'])
        moved=0.;ok=0
        if fail is not None:
            force=0.;acc=-G*sin(a)+drag/mass
        elif s>=STOP-1.e-9:
            s=STOP;v=0.;acc=0.;force=0.
            if stop is None:stop=t
            u=min(1.,max(0.,(t-stop-C['rest_s'])/C['transfer_s']))
            moved=u*u*(3-2*u)
            if u>=1 and dock is None:dock=t
            if dock is not None and t-dock+1.e-9>=C['confirm_s']:ok=1;status='delivered'
        elif s>=TOP:
            acc=-v*v/(2*(STOP-s));force=mass*acc+drag
            assert -force<=min(limit,upper+PRESS)
        else:
            acc=min((speed-v)/dt,(traction-drag)/mass-G*sin(a))
            force=mass*(acc+G*sin(a))+drag
        if record:path.append((t,s,x,y,a,v,upper,PRESS,force,moved,ok,int(fail is not None),share))
        if ok or (fail is not None and t-fail>=1.42):break
        if fail is None and s<TOP and v+dt*acc<=0:
            fail=(j+1)/hz;status='stalled';v=0.;continue
        if s>=TOP and stop is None and v+dt*acc<=0:s=STOP;v=0.
        else:s+=v*dt+.5*acc*dt*dt;v+=acc*dt
    assert status!='running'
    row=dict(mode='dual',lower_N=PRESS,pizzas=n,mass_kg=mass,hz=hz,limit_N=limit,status=status,
           peak_m=peak,stall_s=fail,stop_s=stop,box_on_shelf_s=dock,end_s=t)
    return (row,np.array(path)) if record else row
def test():
    data=fit()
    if (D/'bench.json').exists():return load('bench.json')
    policies={'fixed'+str(i*10):[i]*32 for i in range(11)}
    policies.update(data['policies'])
    rows=[];mins={}
    for tag,policy in policies.items():
        rr=[dict(policy=tag,**run(f,policy)) for f in LIMITS]
        rows.extend(rr)
        mins[tag]=min([r['limit_N'] for r in rr if r['status']=='delivered'],default=None)
    table('benchmark.csv',rows)
    chosen=mins[str(SEEDS[0])]
    rec={};fine=[]
    for name,tag in [('half','fixed50'),('ai',str(SEEDS[0]))]:
        row,m=run(chosen,policies[tag],record=True)
        rec[name]=row
        np.savez_compressed(D/(name+'.npz'),states=m)
        for hz in (HZ,600,1200):
            fine.append(dict(policy=tag,**run(chosen,policies[tag],hz)))
    table('confirm.csv',fine)
    summary=dict(minimum=mins,display=rec,limit=chosen)
    save('bench.json',summary)
    return summary
if __name__=='__main__':
    if '--fit' in sys.argv:print(fit())
    else:print(test())
