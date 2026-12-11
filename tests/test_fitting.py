import random, unittest
from tide_prediction_engine import fit_constituents, jakarta_synthetic
from tide_prediction_engine.fitting import compare_models
from tide_prediction_engine.model import HarmonicTerm, TideModel
from tide_prediction_engine.validation import phase_difference_deg

class TestFitting(unittest.TestCase):
    def test_recovers_jakarta_exactly_no_noise(self):
        truth=jakarta_synthetic()
        series=truth.predict(0,60*24,1.0)
        result=fit_constituents([t for t,_ in series],[h for _,h in series])
        self.assertAlmostEqual(result.model.h0_m,truth.h0_m,places=9)
        for row in compare_models(truth,result.model):
            self.assertLess(abs(row["amplitude_error_m"]),1e-9,row)
            self.assertLess(abs(row["phase_error_deg"]),1e-6,row)
        self.assertLess(result.rmse_m,1e-12)
        self.assertAlmostEqual(result.r_squared,1.0,places=12)
    def test_recovers_subset(self):
        truth=TideModel(0.7,(HarmonicTerm("M2",0.4,30.0),HarmonicTerm("K1",0.2,200.0)))
        series=truth.predict(0,45*24,1.0)
        result=fit_constituents([t for t,_ in series],[h for _,h in series],
                                names=("M2","K1"))
        self.assertAlmostEqual(result.model.amplitude("M2"),0.4,places=9)
        self.assertAlmostEqual(result.model.term("K1").phase_deg,200.0,places=6)
    def test_noisy_fit_close(self):
        truth=jakarta_synthetic()
        rng=random.Random(7)
        series=[(t,h+rng.gauss(0,0.01)) for t,h in truth.predict(0,90*24,1.0)]
        result=fit_constituents([t for t,_ in series],[h for _,h in series])
        self.assertLess(result.rmse_m,0.02)
        self.assertAlmostEqual(result.model.amplitude("K1"),0.32,delta=0.01)
        self.assertLess(abs(phase_difference_deg(
            result.model.term("K1").phase_deg,210.0)),3.0)
    def test_too_few_observations(self):
        with self.assertRaises(ValueError):
            fit_constituents([0,1,2],[1,1,1])
    def test_length_mismatch(self):
        with self.assertRaises(ValueError): fit_constituents([0,1],[1])
    def test_duplicate_names(self):
        with self.assertRaises(ValueError):
            fit_constituents(list(range(50)),[0.0]*50,names=("M2","M2"))
