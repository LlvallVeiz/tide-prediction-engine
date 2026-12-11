import unittest
from tide_prediction_engine import classify_tide, get_scenario
from tide_prediction_engine.scenarios import SCENARIOS

class TestScenarios(unittest.TestCase):
    def test_regimes(self):
        self.assertEqual(classify_tide(get_scenario("jakarta"))[1],"mixed, mainly diurnal")
        self.assertEqual(classify_tide(get_scenario("semidiurnal"))[1],"semidiurnal")
        self.assertEqual(classify_tide(get_scenario("diurnal"))[1],"diurnal")
    def test_jakarta_labelled_synthetic(self):
        self.assertIn("NOT BMKG",get_scenario("jakarta").label)
    def test_unknown_scenario(self):
        with self.assertRaises(ValueError): get_scenario("atlantis")
    def test_all_scenarios_have_terms(self):
        for name in SCENARIOS:
            self.assertGreater(len(get_scenario(name).terms),0)
