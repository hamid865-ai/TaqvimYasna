# -*- coding: utf-8 -*-
import unittest
from datetime import date
from main import g2j, j2g

class JalaliCalendarTests(unittest.TestCase):
    def test_nowruz_1405(self):
        self.assertEqual(g2j(2026, 3, 21), (1405, 1, 1))
        self.assertEqual(j2g(1405, 1, 1), date(2026, 3, 21))

    def test_month_boundaries(self):
        self.assertEqual(g2j(2026, 9, 22), (1405, 6, 31))
        self.assertEqual(g2j(2026, 9, 23), (1405, 7, 1))

    def test_round_trip(self):
        for y in range(1980, 2041):
            for m in (1, 3, 6, 7, 9, 12):
                g = date(y, m, 15)
                jy, jm, jd = g2j(g.year, g.month, g.day)
                self.assertEqual(j2g(jy, jm, jd), g)

if __name__ == "__main__":
    unittest.main()
