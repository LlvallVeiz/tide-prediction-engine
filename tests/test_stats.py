import math, unittest
from tide_prediction_engine import (classify_form_factor, diurnal_demo,
    form_factor, jakarta_synthetic, semidiurnal_demo, series_stats)
from tide_prediction_engine.model import HarmonicTerm, TideModel

class TestStats(unittest.TestCase):
    def test_form_factor_hand_computed_jakarta(self):
        # (0.32+0.24)/(0.18+0.07) = 0.56/0.25 = 2.24
        self.assertAlmostEqual(form_factor(jakarta_synthetic()),2.24,places=12)
    def test_form_factor_demos(self):
        self.assertAlmostEqual(form_factor(semidiurnal_demo()),0.14/1.25,places=12)
        self.assertAlmostEqual(form_factor(diurnal_demo()),0.95/0.11,places=12)
    def test_classification_bands(self):
        self.assertEqual(classify_form_factor(0.25),"semidiurnal")
        self.assertEqual(classify_form_factor(0.26),"mixed, mainly semidiurnal")
        self.assertEqual(classify_form_factor(1.5),"mixed, mainly semidiurnal")
        self.assertEqual(classify_form_factor(2.24),"mixed, mainly diurnal")
        self.assertEqual(classify_form_factor(3.0),"mixed, mainly diurnal")
        self.assertEqual(classify_form_factor(3.01),"diurnal")
    def test_pure_diurnal_infinite(self):
        m=TideModel(0.0,(HarmonicTerm("K1",0.5,0.0),))
        self.assertTrue(math.isinf(form_factor(m)))
    def test_series_stats(self):
        s=series_stats([(0,1.0),(1,2.0),(2,3.0)])
        self.assertEqual((s.count,s.mean_m,s.min_m,s.max_m,s.range_m),(3,2.0,1.0,3.0,2.0))
        self.assertAlmostEqual(s.std_m,math.sqrt(2/3))
    def test_empty_series(self):
        with self.assertRaises(ValueError): series_stats([])
