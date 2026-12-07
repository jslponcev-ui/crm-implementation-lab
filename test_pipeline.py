import sqlite3
import unittest
from crm import intake, advance
from pipeline_report import report

class ReportTests(unittest.TestCase):
    def test_empty(self):
        with sqlite3.connect(":memory:") as db:
            self.assertIsNone(report(db)["win_rate_closed_pct"])
    def test_closed_denominator(self):
        with sqlite3.connect(":memory:") as db:
            for x in ("a","b","c"):
                intake(db,x+"@example.com","Demo","web")
            for stage in ("qualified","proposal","closed_won"):
                advance(db,"a@example.com",stage)
            advance(db,"b@example.com","closed_lost")
            result=report(db)
            self.assertEqual(result["total"],3)
            self.assertEqual(result["win_rate_closed_pct"],50.0)
