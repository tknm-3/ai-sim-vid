"""Lock flat winners before a single held-out run for each car."""
from pathlib import Path
from statistics import median
import hashlib, json, time
import numpy as np
from sim import C,BASE,run,metrics
from search import D,rank,check,read,csvout,save,load,signature

def distribution(vals):
    xs=list(vals)
    return dict(median=median(xs),min=min(xs),max=max(xs))

def select():
    fixed={}
    curves=[]
    for key in ('evo','random'):
        for seed in C['seeds']:
            hist=list(read(D/f'{key}_{seed}.csv'))
            n=C['search']['n']
            assert len(hist)==C['search']['generations']*n
            for k in range(0,len(hist),n):
                part=hist[k:k+n]
                pool=rank(part)
                curves.append(dict(method=key,seed=seed,gen=k//n+1,best=pool[0]['score'],
                                   median=median(i['score'] for i in pool),valid=len(pool),
                                   median_c=median(i['circularity'] for i in part),
                                   median_radial_sd=median(i['radial_sd'] for i in part)))
            fixed[f'{key}_{seed}']=rank(hist[-n:] if key=='evo' else hist)[0]
    seed=sorted(C['seeds'],key=lambda k:fixed[f'evo_{k}']['score'])[2]
    hist=list(read(D/f'evo_{seed}.csv'))
    best=fixed[f'evo_{seed}']
    # A high vertical excursion among candidates not retained as parents.
    other=[i for i in rank(hist[:n])[16:] if i['parent']==-1]
    def bounce(i):
        a=run(i['gene'],11,record=True)['states']
        return float(np.ptp(a[:,0,1]))
    cast=dict(first=rank(hist[:n])[0],mid=rank(hist[49*n:50*n])[0],
              last=best,replay=max(other,key=bounce))
    children=rank(hist[n:2*n])
    cast['child']=next(i for i in children if hist[i['parent']]['gene']!=i['gene'])
    cast['parent']=hist[cast['child']['parent']]
    return dict(protocol=signature(),representative=seed,reason='median final flat winner (3rd of 5); first, mid and last are generation winners; replay is the largest chassis vertical range among G1 non-parents, angle 11; child is the best mutated G2 car',cast=cast,winners=fixed),curves

def lock():
    fixed,curves=select()
    p=D/'selection.json'
    if p.exists():
        assert load(p)==fixed,'Winner selection changed'
    else:
        save(p,fixed)
    csvout(D/'generations.csv',curves)
    return fixed

def store_motion(key,g,angle,steps=(),hz=C['hz']):
    p=D/('motion_'+key+'.npz')
    if not p.exists():
        result=run(g,angle,steps,hz,record=True)
        tmp=p.with_suffix('.tmp.npz')
        np.savez_compressed(tmp,states=result.pop('states'),deg=angle,hz=hz,
                            shape=json.dumps(g),steps=json.dumps(steps),signature=signature(),**result)
        tmp.replace(p)
    with np.load(p) as z:
        assert z['signature']==signature() and z['shape']==json.dumps(g) and z['steps']==json.dumps(steps)
        assert z['deg']==angle and z['hz']==hz
        if str(z['error']): raise ValueError(f"{key}: {z['error']}")
        return float(z['x']),float(z['penetration'])

def evaluate():
    check()
    f=lock()
    winners=f['winners']
    genes={**{k:k for k in BASE},**{k:v['gene'] for k,v in winners.items()}}
    for k,v in f['cast'].items():
        x,_=store_motion('flat_'+k,v['gene'],11)
        assert abs(x-v['x11'])<1e-8
    scores={}
    for k,g in genes.items():
        angles=C['angles_deg']
        def flat(hz):
            a=[run(g,d,hz=hz) for d in angles]
            assert all(not i['error'] for i in a)
            return [i['x'] for i in a]
        reg=flat(C['hz'])
        half=flat(C['hz']*2)
        quarter=flat(C['hz']*4)
        x,_=store_motion('flat_'+k,g,11)
        assert abs(x-reg[1])<1e-8
        if k in winners:assert abs(sum(reg)/3-winners[k]['score'])<1e-8
        c,sd=metrics(g)
        scores[k]=dict(name=k,x0=reg[0],x11=reg[1],x23=reg[2],flat=sum(reg)/3,
                    half=sum(half)/3,quarter=sum(quarter)/3,half_angles=half,quarter_angles=quarter,
                    circularity=c,radial_sd=sd)
    # Single pass. Neither training nor selection consults step results.
    for k,g in genes.items():
        hold=C['holdout']
        x,p=store_motion('step_'+k,g,hold['angle_deg'],hold['steps_x_height_m'])
        scores[k].update(steps=x,step_overlap=p)
    csvout(D/'vehicles.csv',list(scores.values()))
    records=[]
    init=[]
    for i,seed in enumerate(C['seeds'],1):
        evo=scores[f'evo_{seed}']
        rnd=scores[f'random_{seed}']
        hist=list(read(D/f'evo_{seed}.csv'))
        first=hist[:C['search']['n']]
        last=hist[-C['search']['n']:]
        init.extend(first)
        b=rank(first)[0]
        records.append(dict(trial=i,seed=seed,evo=evo['flat'],random=rnd['flat'],delta_random=evo['flat']-rnd['flat'],
                    delta_circle=evo['flat']-scores['circle']['flat'],delta_dodecagon=evo['flat']-scores['dodecagon']['flat'],
                    c_initial_winner=b['circularity'],c_final_winner=evo['circularity'],
                    sd_initial_winner=b['radial_sd'],sd_final_winner=evo['radial_sd'],
                    c_initial_population=median(t['circularity'] for t in first),
                    c_final_population=median(t['circularity'] for t in last),
                    sd_initial_population=median(t['radial_sd'] for t in first),
                    sd_final_population=median(t['radial_sd'] for t in last),
                    steps=evo['steps'],random_steps=rnd['steps'],evo_half=evo['half'],evo_quarter=evo['quarter']))
    csvout(D/'trials.csv',records)
    ranges={k:distribution(x[k] for x in records) for k in list(records[0])[2:]}
    orders={key:sorted(scores,key=lambda k:-scores[k][key]) for key in ('flat','half','quarter','steps')}
    report=dict(trials=records,vehicles=scores,stats=ranges,orders=orders,initial_n=len(init),
        initial_c=distribution(r['circularity'] for r in init),initial_sd=distribution(r['radial_sd'] for r in init),
        initial_c_ge_095=sum(r['circularity']>=.95 for r in init),representative=f['representative'])
    save(D/'summary.json',report)
    print(json.dumps({'stats':ranges,'ranks':orders,'selected':f['representative']},indent=2))
    for v in scores.values(): print(v['name'],*(round(v[k],5) for k in ('flat','half','quarter','steps','circularity','step_overlap')))
if __name__=='__main__':evaluate()
