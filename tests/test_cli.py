import io, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from tide_prediction_engine.cli import main

def run(argv):
    buf=io.StringIO()
    with redirect_stdout(buf):
        code=main(argv)
    return code,buf.getvalue()

class TestCli(unittest.TestCase):
    def test_fit_synthetic(self):
        code,out=run(["fit","--days","60"])
        self.assertEqual(code,0)
        self.assertIn("F=2.240",out); self.assertIn("mixed, mainly diurnal",out)
    def test_predict_stdout(self):
        code,out=run(["predict","--days","1","--step-hours","6"])
        self.assertEqual(code,0)
        self.assertTrue(out.startswith("t_hours,height_m"))
        self.assertEqual(len(out.strip().splitlines()),6)
    def test_extremes(self):
        code,out=run(["extremes","--days","3"])
        self.assertEqual(code,0); self.assertIn("high",out); self.assertIn("low",out)
    def test_synth_then_fit_file(self):
        with tempfile.TemporaryDirectory() as d:
            obs=str(Path(d)/"obs.csv")
            code,_=run(["synth","--days","60","--out",obs])
            self.assertEqual(code,0)
            code,out=run(["fit","--input",obs])
            self.assertEqual(code,0); self.assertIn("RMSE=",out)
    def test_report_writes_files(self):
        with tempfile.TemporaryDirectory() as d:
            code,out=run(["report","--out-dir",d,"--days","2"])
            self.assertEqual(code,0)
            for name in ("prediction.csv","constituents.csv","tide_curve.svg","report.md"):
                self.assertTrue((Path(d)/name).exists(),name)
    def test_missing_input_returns_2(self):
        code,_=run(["fit","--input","/nonexistent/obs.csv"])
        self.assertEqual(code,2)
