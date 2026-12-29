"""Chunked, reproducible search. Selection only sees flat-road scores."""
import csv, hashlib, json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
from statistics import median
from pathlib import Path
import pymunk
from sim import C,ROOT,BASE,FAST,metrics,score

D=ROOT/'data'
D.mkdir(exist_ok=True)
WORKERS=int(os.getenv("WORKERS","4"))
SOURCES=['sim.py','step.c','search.py','requirements.txt','config.json']
def signature():
    return hashlib.sha256(b''.join((ROOT/x).read_bytes() for x in SOURCES)+
                          str((sys.version,pymunk.version,pymunk.chipmunk_version)).encode()).hexdigest()

def save(p,x):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    tmp.replace(p)

def load(p):
    return json.loads(p.read_text())

def csvout(p,rows):
    tmp=p.with_suffix('.tmp')
    with tmp.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    tmp.replace(p)

def check():
    p=D/'protocol.json'
    sig=signature()
    if p.exists() and load(p)['signature'] !=sig:
        raise RuntimeError('Simulation or config changed. Archive the entire data directory before a new run.')
    if not p.exists():
        save(p,dict(signature=sig,python=sys.version,pymunk=pymunk.version,chipmunk=pymunk.chipmunk_version,
                    accelerated=bool(FAST),config=C))

def fresh(r):
    return [r.uniform(C['min_gene'],1.) for _ in range(C['rays'])]

def mutate(r,parent):
    def m(x):
        if r.random()>=C['mutation_probability']: return x
        return max(C['min_gene'],min(1.,x+r.gauss(0,C['mutation_sd'])))
    return [m(x) for x in parent]

def rank(rows):
    return sorted((x for x in rows if x['score'] is not None),key=lambda x:-x['score'])

def read(p):
    with p.open() as f:
        for row in csv.DictReader(f):
            for k in ['seed','gen','id','parent']: row[k]=int(row[k])
            for k in ['score','x0','x11','x23','penetration','circularity','radial_sd']:
                row[k]=float(row[k]) if row[k] else None
            row['gene']=json.loads(row['gene'])
            yield row

def trial(kind,seed,executor):
    hp=C['pilot' if kind=='pilot' else 'search']
    n=hp['n']
    rng=random.Random(seed+(C['random_offset'] if kind=='random' else 0))
    p=D/f'{kind}_{seed}.csv'
    if p.exists():
        hist=list(read(p))
        assert len(hist)==hp['generations']*n
        return hist
    parents=[]
    hist=[]
    for gen in range(1,hp['generations']+1):
        pop=[]
        for j in range(n):
            if gen==1 or kind=='random':
                gene,parent=fresh(rng),-1
            else:
                elite=j<hp['elite']
                mom=parents[j] if elite else rng.choice(parents)
                parent=mom['id']
                gene=mom['gene'] if elite else mutate(rng,mom['gene'])
            pop.append(dict(seed=seed,gen=gen,id=len(hist)+j,parent=parent,gene=gene))
        results=executor.map(score,[a['gene'] for a in pop],chunksize=max(1,n//(WORKERS*4)))
        for a,(v,xs,bad,depth) in zip(pop,results):
            circ,sd=metrics(a['gene'])
            a.update(score=v,x0=xs[0],x11=xs[1],x23=xs[2],errors='|'.join(bad),penetration=depth,
                     circularity=circ,radial_sd=sd)
        parents=rank(pop)[:hp['parents']]
        assert len(parents)==hp['parents']
        hist+=pop
        if gen%25==0 or kind=='pilot':
            print(kind,seed,gen,'best/median',round(parents[0]['score'],3),
                  round(median(t['score'] for t in rank(pop)),3),flush=True)
    csvout(p,hist)
    return hist

def main(pilot):
    check()
    start=time.perf_counter()
    with ProcessPoolExecutor(WORKERS) as e:
        if pilot:
            samples=[fresh(random.Random(i)) for i in range(16)]
            t=time.perf_counter()
            single=list(map(score,samples))
            serial=time.perf_counter()-t
            assert single==list(e.map(score,samples))
            t=time.perf_counter()
            hist=trial('pilot',C['pilot']['seed'],e)
            elapsed=time.perf_counter()-t
            base={g:score(g) for g in BASE}
            assert all(x[0] is not None for x in base.values())
            out=dict(workers=WORKERS,single_ms=1000*serial/(len(samples)*3),pilot_wall=elapsed,
                     estimated_search_s=elapsed*(2*len(C['seeds'])*C['search']['n']*C['search']['generations']/len(hist)),baselines=base)
            if not (D/'timing_pilot.json').exists(): save(D/'timing_pilot.json',out)
            print(out)
        else:
            for seed in C['seeds']:
                for method in ('evo','random'):
                    t=time.perf_counter()
                    hist=trial(method,seed,e)
                    print(method,seed,'best',rank(hist)[0]['score'],'invalid',len(hist)-len(rank(hist)),
                          'wall_s',round(time.perf_counter()-t,2),flush=True)
            if not (D/'timing_search.json').exists():
                save(D/'timing_search.json',dict(workers=WORKERS,elapsed_s=time.perf_counter()-start))

if __name__=='__main__':
    main(sys.argv[1]=='pilot')
