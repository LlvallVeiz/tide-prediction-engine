import math, unittest
from tide_prediction_engine import find_extremes, find_model_extremes, jakarta_synthetic
from tide_prediction_engine.extremes import mean_high_low
from tide_prediction_engine.model import HarmonicTerm, TideModel

class TestExtremes(unittest.TestCase):
    def test_pure_s2_extremes(self):
        m=TideModel(1.0,(HarmonicTerm("S2",0.5,0.0),))
        extremes=find_model_extremes(m,0,36,step_hours=0.05)
        highs=[e for e in extremes if e.kind=="high"]
        lows=[e for e in extremes if e.kind=="low"]
        self.assertEqual([round(e.t_hours) for e in highs],[12,24,36-12+12][:len(highs)])
        for e in highs: self.assertAlmostEqual(e.height_m,1.5,places=3)
        for e in lows: self.assertAlmostEqual(e.height_m,0.5,places=3)
    def test_parabolic_refinement_beats_grid(self):
        # cos peak between samples: refined height must exceed sampled max.
        series=[(t,math.cos(2*math.pi*(t-0.37)/12.0)) for t in range(25)]
        extremes=find_extremes(series)
        high=max(extremes,key=lambda e:e.height_m)
        self.assertGreater(high.height_m,max(h for _,h in series))
        self.assertAlmostEqual(high.t_hours,12.37,delta=0.05)
    def test_alternation_jakarta(self):
        extremes=find_model_extremes(jakarta_synthetic(),0,7*24)
        kinds=[e.kind for e in extremes]
        for a,b in zip(kinds,kinds[1:]): self.assertNotEqual(a,b)
        self.assertGreaterEqual(len(extremes),8)
    def test_short_series(self):
        self.assertEqual(find_extremes([(0,1.0),(1,2.0)]),[])
    def test_mean_high_low(self):
        extremes=find_model_extremes(jakarta_synthetic(),0,7*24)
        mh,ml=mean_high_low(extremes)
        self.assertGreater(mh,ml)
