import unittest
from tide_prediction_engine.validation import (phase_difference_deg,
    require_finite_series, require_increasing_times, require_positive)

class TestValidation(unittest.TestCase):
    def test_phase_difference_wraps(self):
        self.assertAlmostEqual(phase_difference_deg(10,350),20.0)
        self.assertAlmostEqual(phase_difference_deg(350,10),-20.0)
        self.assertAlmostEqual(phase_difference_deg(0,0),0.0)
    def test_finite_series(self):
        require_finite_series([(0,1.0)])
        with self.assertRaises(ValueError):
            require_finite_series([(0,float("nan"))])
    def test_increasing_times(self):
        require_increasing_times([0,1,2])
        with self.assertRaises(ValueError): require_increasing_times([0,2,2])
    def test_positive(self):
        self.assertEqual(require_positive(1.5,"x"),1.5)
        with self.assertRaises(ValueError): require_positive(0,"x")
