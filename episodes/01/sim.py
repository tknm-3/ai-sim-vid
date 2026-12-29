"""Rigid body model. All coordinates in metres. No renderer or test selection here."""
import ctypes as ct
import json, math
from pathlib import Path
import numpy as np
import pymunk as pm
from pymunk import _chipmunk as cp

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT/'config.json').read_text())
R = C['radius']
BASE = ['triangle','square','dodecagon','circle']
N = {'triangle':3,'square':4,'dodecagon':12}

def cross(p,q):
    return p[0]*q[1]-p[1]*q[0]

def outline(gene):
    if isinstance(gene,str):
        if gene=='circle': return []
        gene = [1.]*N[gene]
    assert min(gene)>0 and len(gene)>=3
    angles = [2*math.pi*i/len(gene) for i in range(len(gene))]
    pts = [(R*r/max(gene)*math.cos(a),R*r/max(gene)*math.sin(a)) for a,r in zip(angles,gene)]
    # All input points are radial, but some may be interior to the convex hull.
    def half(seq):
        h=[]
        for p in seq:
            while len(h)>1 and cross((h[-1][0]-h[-2][0],h[-1][1]-h[-2][1]),
                                     (p[0]-h[-1][0],p[1]-h[-1][1]))<=1e-12:
                h.pop()
            h.append(p)
        return h[:-1]
    pts.sort()
    h=half(pts)+half(reversed(pts))
    assert len(h)>=3 and all(cross(a,b)>1e-10 for a,b in zip(h,h[1:]+h[:1]))
    return h

def metrics(gene):
    h=outline(gene)
    if not h: return 1.,0.
    edge=list(zip(h,h[1:]+h[:1]))
    area=sum(cross(a,b) for a,b in edge)/2
    per=sum(math.dist(a,b) for a,b in edge)
    # Ray intersections with the actual polygon, including between gene directions.
    ang=np.arange(360)*math.pi/180
    x,y=np.cos(ang),np.sin(ang)
    inv=np.maximum.reduce([((b[1]-a[1])*x-(b[0]-a[0])*y)/cross(a,b) for a,b in edge])
    return 4*math.pi*area/per**2,float(np.std(1/inv))

def build(gene,deg,steps=(),drive=True):
    h=outline(gene)
    s=pm.Space()
    s.gravity=(0,-C['gravity'])
    s.iterations=C['iterations']
    s.collision_slop=0.0005
    s.collision_bias=(1-0.15)**60
    road=[]
    for x,height in [(-100,0),*steps]:
        b=pm.Poly(s.static_body,[(x,-3),(100,-3),(100,height),(x,height)])
        b.friction=C['friction']
        s.add(b)
        road.append(b)
    a=math.radians(deg)
    y=-min((math.sin(a)*px+math.cos(a)*py for px,py in h),default=-R)
    m=C['body_mass']
    body=pm.Body(m,pm.moment_for_box(m,C['body_size']))
    body.position=0,y+C['axle_drop']
    frame=pm.Poly.create_box(body,C['body_size'])
    frame.friction=C['friction']
    frame.filter=pm.ShapeFilter(group=1)
    s.add(body,frame)
    bodies,shapes=[body],[frame]
    m=C['wheel_mass']
    if h:
        cog=pm.Poly(None,h).center_of_gravity
        inertia=pm.moment_for_poly(m,h,-cog)
    else:
        cog=(0,0)
        inertia=pm.moment_for_circle(m,0,R)
    for sign in (-1,1):
        wheel=pm.Body(m,inertia)
        wheel.center_of_gravity=cog
        wheel.angle=a
        x=sign*C['wheelbase']/2
        wheel.position=x,y
        tire=pm.Poly(wheel,h) if h else pm.Circle(wheel,R)
        tire.friction=C['friction']
        tire.filter=pm.ShapeFilter(group=1)
        joint=pm.PivotJoint(body,wheel,(x,-C['axle_drop']),(0,0))
        motor=pm.SimpleMotor(body,wheel,C['motor_rate'] if drive else 0)
        motor.max_force=C['torque_limit'] if drive else 0
        s.add(wheel,tire,joint,motor)
        assert abs(tire.bb.bottom)<1e-8 and wheel.local_to_world((0,0)).get_distance((x,y))<1e-8
        bodies.append(wheel)
        shapes.append(tire)
    return s,bodies,shapes,road

FAST=None
if (ROOT/'step.so').exists():
    ct.CDLL(cp.__file__,mode=ct.RTLD_GLOBAL)
    FAST=ct.CDLL(str(ROOT/'step.so')).advance
    FAST.argtypes=[ct.c_void_p]*3+[ct.c_double,ct.c_int,ct.c_double,ct.c_double,ct.c_void_p,ct.c_void_p]
    FAST.restype=ct.c_int

def addr(p):
    return int(cp.ffi.cast('uintptr_t',p))

def run(gene,deg,steps=(),hz=C['hz'],record=False,drive=True,native=True):
    s,b,sh,road=build(gene,deg,steps,drive)
    n=C['seconds']*hz
    data=np.empty((n+1,3,3)) if record else None
    bottom=ct.c_double(0)
    err=0
    if FAST and native and not steps:
        ptr=ct.c_void_p*3
        err=FAST(addr(s._space),ptr(*(addr(o._body) for o in b)),ptr(*(addr(o._shape) for o in sh)),
                 1/hz,n,C['max_penetration_m'],C['max_speed'],ct.byref(bottom),data.ctypes.data if record else None)
    else:
        for i in range(n+1):
            if i: s.step(1/hz)
            for j,o in enumerate(b):
                if not math.isfinite(sum(o.position)+o.angle+o.velocity.length+o.angular_velocity) or o.velocity.length>C['max_speed'] or abs(o.angular_velocity)>100:
                    err=1
                    break
                if record: data[i,j]=*o.position,o.angle
                bottom.value=min(bottom.value,sh[j].bb.bottom)
                for tile in road[1:]:
                    if sh[j].bb.intersects(tile.bb):
                        hit=cp.lib.cpShapesCollide(sh[j]._shape,tile._shape)
                        for k in range(hit.count): bottom.value=min(bottom.value,hit.points[k].distance)
                if bottom.value < -C['max_penetration_m']: err=2
            if err: break
    return dict(x=None if err else b[0].position.x, error=['','diverged','penetration'][err],
                penetration=-bottom.value, states=data)

def score(gene):
    r=[run(gene,a) for a in C['angles_deg']]
    xs=[x['x'] for x in r]
    return (None if None in xs else sum(xs)/len(xs),xs,[x['error'] for x in r],max(x['penetration'] for x in r))
