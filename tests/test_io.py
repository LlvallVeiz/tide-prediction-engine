import tempfile, unittest
from pathlib import Path
from tide_prediction_engine import jakarta_synthetic
from tide_prediction_engine.io_csv import (model_from_dict, model_to_dict,
    read_model_json, read_series_csv, write_constituents_csv,
    write_model_json, write_series_csv)

class TestIo(unittest.TestCase):
    def test_series_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=write_series_csv(Path(d)/"s.csv",[(0,1.25),(1,1.5)])
            self.assertEqual(read_series_csv(path),[(0.0,1.25),(1.0,1.5)])
    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.csv"; p.write_text("x,y\n1,2\n")
            with self.assertRaises(ValueError): read_series_csv(p)
    def test_model_json_roundtrip(self):
        model=jakarta_synthetic()
        with tempfile.TemporaryDirectory() as d:
            path=write_model_json(Path(d)/"m.json",model)
            back=read_model_json(path)
        self.assertEqual(back.h0_m,model.h0_m)
        self.assertEqual(back.constituent_names,model.constituent_names)
        self.assertAlmostEqual(back.height_at(37.5),model.height_at(37.5))
    def test_dict_roundtrip(self):
        model=jakarta_synthetic()
        self.assertEqual(model_from_dict(model_to_dict(model)).terms,model.terms)
    def test_constituents_csv(self):
        with tempfile.TemporaryDirectory() as d:
            path=write_constituents_csv(Path(d)/"c.csv",jakarta_synthetic())
            lines=path.read_text().strip().splitlines()
        self.assertEqual(len(lines),9)  # header + 8 constituents
        self.assertTrue(lines[1].startswith("M2,12.4206012"))
