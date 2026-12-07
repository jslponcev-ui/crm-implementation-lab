import importlib.util
import csv
import io
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).parent

def load(path):
    spec = importlib.util.spec_from_file_location(path.replace("/", "_"), ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

crm = load("crm.py")

class CRMTests(unittest.TestCase):
    def test_idempotent_routing(self):
        with sqlite3.connect(":memory:") as db:
            self.assertTrue(crm.intake(db,"demo@example.com","Demo","web")["created"])
            second = crm.intake(db,"DEMO@example.com","Demo","referral")
            self.assertFalse(second["created"])
            self.assertEqual(second["owner"],"inbound")
    def test_stage_rules(self):
        with sqlite3.connect(":memory:") as db:
            crm.intake(db,"demo@example.com","Demo","web")
            with self.assertRaises(ValueError):
                crm.advance(db,"demo@example.com","closed_won")
            for stage in ("qualified","proposal","closed_won"):
                self.assertEqual(crm.advance(db,"demo@example.com",stage),stage)
            with self.assertRaises(ValueError):
                crm.advance(db,"demo@example.com","new")

