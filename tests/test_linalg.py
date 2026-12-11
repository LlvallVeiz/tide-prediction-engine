import unittest
from tide_prediction_engine.linalg import (SingularMatrixError, least_squares,
                                           normal_equations, solve_linear_system)

class TestLinalg(unittest.TestCase):
    def test_solve_known_system(self):
        # 2x + y = 5 ; x - y = 1  ->  x=2, y=1
        x=solve_linear_system([[2,1],[1,-1]],[5,1])
        self.assertAlmostEqual(x[0],2.0); self.assertAlmostEqual(x[1],1.0)
    def test_solve_needs_pivot(self):
        x=solve_linear_system([[0,1],[1,0]],[3,4])
        self.assertEqual(x,[4.0,3.0])
    def test_singular_raises(self):
        with self.assertRaises(SingularMatrixError):
            solve_linear_system([[1,2],[2,4]],[3,6])
    def test_inputs_not_mutated(self):
        a=[[2.0,0.0],[0.0,2.0]]; b=[4.0,6.0]
        solve_linear_system(a,b)
        self.assertEqual(a,[[2.0,0.0],[0.0,2.0]]); self.assertEqual(b,[4.0,6.0])
    def test_normal_equations(self):
        ata,aty=normal_equations([[1,0],[1,1],[1,2]],[1,2,3])
        self.assertEqual(ata,[[3,3],[3,5]]); self.assertEqual(aty,[6,8])
    def test_least_squares_line(self):
        # y = 1 + 2t exactly
        design=[[1,t] for t in range(5)]; y=[1+2*t for t in range(5)]
        coeffs=least_squares(design,y)
        self.assertAlmostEqual(coeffs[0],1.0); self.assertAlmostEqual(coeffs[1],2.0)
    def test_shape_validation(self):
        with self.assertRaises(ValueError): solve_linear_system([[1,2]],[1])
        with self.assertRaises(ValueError): normal_equations([],[])
