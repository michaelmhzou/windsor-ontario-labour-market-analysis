import unittest
import pandas as pd
from src.monitor import periods

class RefreshTests(unittest.TestCase):
    def setUp(self):
        self.base=list(map(str,range(2019,2026)))+list(map(str,pd.period_range("2025-01","2026-11",freq="M")))

    def test_new_year(self):
        y,m=periods(self.base+["2026-12","2027-01","2026"],self.base)
        self.assertEqual((y[-1],m[-1]),("2026","2027-01"))

    def test_regression(self):
        with self.assertRaises(ValueError):
            periods(self.base,self.base+["2026-12"])

    def test_gap(self):
        with self.assertRaises(ValueError):
            periods(self.base+["2027-01"],self.base)
