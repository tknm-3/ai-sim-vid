from stage import *
from encode import write
def draw(i):
    f=begin(False,False)
    phase=i//150
    role=['single','extra','rescue'][phase]
    t=(i%150)/30
    row=OUT[role]
    if phase==1:
        if t<2.8:exterior(f,role,min(OUT[role]['end_s'],row['stall_s']-1.35+t),1)
        else:result(f,role,t)
    elif t<1.75:exterior(f,role,row['stop_s']-3.92+t*2,2)
    else:arrival(f,role,t-1.75)
    foot(f,['上だけ駆動で、まずは一枚。','同じ車に、八枚積んだら？','上下とも駆動。八枚届く？'][phase])
    return f
if __name__=='__main__':write('pilot3',450,draw,sound=False)
