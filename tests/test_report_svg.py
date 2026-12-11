import unittest
from tide_prediction_engine import find_model_extremes, jakarta_synthetic
from tide_prediction_engine.report import build_report
from tide_prediction_engine.svg import render_svg

class TestReportSvg(unittest.TestCase):
    def setUp(self):
        self.model=jakarta_synthetic()
        self.series=self.model.predict(0,7*24,0.25)
        self.extremes=find_model_extremes(self.model,0,7*24)
    def test_report_contents(self):
        text=build_report(self.model,self.series,self.extremes)
        for needle in ("2.240","mixed, mainly diurnal","M2","K1",
                       "Mean sea level","High and low waters","NOT BMKG"):
            self.assertIn(needle,text)
    def test_svg_structure(self):
        svg=render_svg(self.series,"Test title",self.extremes)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("<polyline",svg)
        self.assertIn("Test title",svg)
        self.assertIn("<circle",svg)  # extreme markers
    def test_svg_needs_two_points(self):
        with self.assertRaises(ValueError): render_svg([(0,1.0)])
