import csv
import io
import subprocess
import sys
import unittest
from pathlib import Path

from planner import plan

ROOT = Path(__file__).resolve().parent

class PlannerTests(unittest.TestCase):
    def test_demo_cli(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "planner.py"), str(ROOT / "demo.csv")],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stdout, "sku,reorder_point,order_units\nADAPTER,10,0\nCABLE,19,7\n")

    def test_duplicate_after_trimming_is_rejected(self):
        rows = csv.DictReader(io.StringIO(
            "sku,on_hand,daily_demand,lead_days,buffer\nA,5,2,2,1\n A,6,2,2,1\n"
        ))
        with self.assertRaisesRegex(ValueError, "row 3: duplicate SKU A"):
            plan(rows)

if __name__ == "__main__":
    unittest.main()
