// Optional fast path. Uses the double precision ABI bundled with Pymunk 7.2.
#include <math.h>
typedef struct { double x,y; } V;
typedef struct { double l,b,r,t; } BB;
extern void cpSpaceStep(void *, double);
extern V cpBodyGetPosition(void *);
extern V cpBodyGetVelocity(void *);
extern double cpBodyGetAngle(void *);
extern double cpBodyGetAngularVelocity(void *);
extern BB cpShapeGetBB(void *);

int advance(void *space, void **bodies, void **shapes, double dt, int count,
            double limit, double maxv, double *bottom, double *states) {
    for (int i=0; i<=count; ++i) {
        if(i) cpSpaceStep(space,dt);
        for (int j=0; j<3; ++j) {
            V p=cpBodyGetPosition(bodies[j]), v=cpBodyGetVelocity(bodies[j]);
            double a=cpBodyGetAngle(bodies[j]), w=cpBodyGetAngularVelocity(bodies[j]);
            double y=cpShapeGetBB(shapes[j]).b;
            if (!isfinite(p.x+p.y+v.x+v.y+a+w+y) || v.x*v.x+v.y*v.y>maxv*maxv || fabs(w)>100.) return 1;
            if(y < *bottom) *bottom=y;
            if(y < -limit) return 2;
            if(states) {
                *states++=p.x; *states++=p.y; *states++=a;
            }
        }
    }
    return 0;
}
