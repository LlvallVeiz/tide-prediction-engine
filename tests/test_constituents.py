import math, unittest
from tide_prediction_engine.constituents import CONSTITUENTS, get_constituent

class TestConstituents(unittest.TestCase):
    def test_periods(self):
        expected={"M2":12.4206012,"S2":12.0,"N2":12.65834751,"K1":23.93447213,
                  "O1":25.81933871,"P1":24.06588766,"Q1":26.86835,"M4":6.2103006}
        for name,period in expected.items():
            self.assertAlmostEqual(get_constituent(name).period_hours,period,places=7)
    def test_m4_is_half_m2(self):
        self.assertAlmostEqual(get_constituent("M4").period_hours*2,
                               get_constituent("M2").period_hours,places=6)
    def test_speed_matches_noaa(self):
        # NOAA publishes M2 speed 28.984104 deg/h, S2 30.0, K1 15.041069.
        self.assertAlmostEqual(get_constituent("M2").speed_deg_per_hour,28.984104,places=5)
        self.assertAlmostEqual(get_constituent("S2").speed_deg_per_hour,30.0,places=9)
        self.assertAlmostEqual(get_constituent("K1").speed_deg_per_hour,15.041069,places=5)
    def test_omega(self):
        info=get_constituent("s2")  # case-insensitive
        self.assertAlmostEqual(info.angular_frequency,2*math.pi/12.0)
        self.assertAlmostEqual(info.cycles_per_day,2.0)
    def test_unknown_raises(self):
        with self.assertRaises(ValueError): get_constituent("X9")
    def test_catalogue_size(self):
        self.assertEqual(len(CONSTITUENTS),8)
