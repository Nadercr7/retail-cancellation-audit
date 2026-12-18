import csv
import unittest
from decimal import Decimal

class Audit(unittest.TestCase):
    def test_totals(self):
        for report in ("markets.csv", "monthly.csv"):
            with open(report, encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(sum(int(r["Review lines"]) for r in rows), 2517)
            self.assertEqual(sum(int(r["Lines"]) for r in rows), 541909)
            for r in rows:
                difference = Decimal(r["Gross GBP"]) - Decimal(r["Cancelled GBP"]) - Decimal(r["Net GBP"])
                self.assertLess(abs(difference), Decimal(".01"))
                self.assertNotIn("CustomerID", r)
