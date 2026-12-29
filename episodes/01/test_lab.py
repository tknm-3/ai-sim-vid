import unittest,math,random
from unittest.mock import patch
import numpy as np
import sim,search

class Lab(unittest.TestCase):
    def test_parked(self):
        a=sim.run('circle',0,drive=False,record=True)
        self.assertLess(np.abs(a['states'][:,0,0]).max(),1e-5)
    def test_seed_and_native(self):
        def reproduce():
            g=search.fresh(random.Random(123))
            return sim.run(g,23,record=True)['states']
        ref=reproduce()
        np.testing.assert_allclose(ref,reproduce(),atol=1e-9,rtol=0)
        np.testing.assert_allclose(ref,sim.run(search.fresh(random.Random(123)),23,record=True,native=False)['states'],atol=1e-8,rtol=0)
    def test_shapes_and_start(self):
        for g in sim.BASE+[search.fresh(random.Random(k)) for k in range(16)]:
            h=sim.outline(g)
            if h:
                self.assertAlmostEqual(max(math.hypot(*p) for p in h),sim.R)
                self.assertTrue(all(sim.cross(a,b)>0 for a,b in zip(h,h[1:]+h[:1])))
            for a in sim.C['angles_deg']:
                s,b,sh,_=sim.build(g,a)
                self.assertTrue(all(abs(z.bb.bottom)<1e-8 for z in sh[1:]))
                self.assertTrue(all(o.velocity.length==0 and o.angular_velocity==0 for o in b))
    def test_baselines(self):
        self.assertTrue(all(sim.score(g)[0]!=None for g in sim.BASE))
        self.assertGreater(sim.score('circle')[0],0)
    def test_no_holdout_in_search(self):
        real=sim.run
        with patch.object(sim,'run',wraps=real) as run:
            search.score(search.fresh(random.Random(3)))
            self.assertEqual([c.args[1] for c in run.call_args_list],sim.C['angles_deg'])
            self.assertTrue(all(len(c.args)==2 and not c.kwargs for c in run.call_args_list))
            self.assertNotIn(sim.C['holdout']['angle_deg'],sim.C['angles_deg'])
