import math, unittest
from tide_prediction_engine.model import HarmonicTerm, TideModel

class TestModel(unittest.TestCase):
    def test_single_cosine_at_zero(self):
        m=TideModel(1.0,(HarmonicTerm("S2",0.5,0.0),))
        self.assertAlmostEqual(m.height_at(0.0),1.5)
        self.assertAlmostEqual(m.height_at(3.0),1.0)   # quarter period
        self.assertAlmostEqual(m.height_at(6.0),0.5)   # half period
    def test_phase_lag(self):
        m=TideModel(0.0,(HarmonicTerm("S2",1.0,90.0),))
        self.assertAlmostEqual(m.height_at(0.0),0.0)
        self.assertAlmostEqual(m.height_at(3.0),1.0)   # peak delayed 90deg=3h
    def test_phase_normalised(self):
        self.assertEqual(HarmonicTerm("M2",0.1,370.0).phase_deg,10.0)
        self.assertEqual(HarmonicTerm("M2",0.1,-10.0).phase_deg,350.0)
    def test_negative_amplitude_rejected(self):
        with self.assertRaises(ValueError): HarmonicTerm("M2",-0.1,0.0)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            TideModel(0.0,(HarmonicTerm("M2",0.1,0),HarmonicTerm("M2",0.2,0)))
    def test_predict_grid(self):
        m=TideModel(2.0,())
        series=m.predict(0,24,6)
        self.assertEqual([t for t,_ in series],[0,6,12,18,24])
        self.assertTrue(all(h==2.0 for _,h in series))
    def test_predict_validation(self):
        m=TideModel(0.0,())
        with self.assertRaises(ValueError): m.predict(0,10,0)
        with self.assertRaises(ValueError): m.predict(10,0,1)
    def test_derivative_sign(self):
        m=TideModel(0.0,(HarmonicTerm("S2",1.0,0.0),))
        self.assertAlmostEqual(m.derivative_at(0.0),0.0)
        self.assertLess(m.derivative_at(1.0),0.0)  # falling after peak
    def test_amplitude_lookup_missing_is_zero(self):
        self.assertEqual(TideModel(0.0,()).amplitude("K1"),0.0)
