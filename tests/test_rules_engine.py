import sys
import unittest
from pathlib import Path

# Ensure src is on the path for imports
BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "src"
sys.path.insert(0, str(SRC))

from award_ceremony.rules_engine import process_awards


class TestRulesEngine(unittest.TestCase):
    def test_sample_awards(self):
        base = BASE
        students = base / "data" / "students_sample.csv"
        activities = base / "data" / "activities_sample.csv"
        rules = base / "rules" / "rules_sample.json"

        df = process_awards(str(students), str(activities), str(rules))
        rows = {row["StudentID"]: row for _, row in df.iterrows()}
        self.assertEqual(rows[1001]["Awards"], "Honor Roll; Arts Award")
        self.assertEqual(rows[1002]["Awards"], "Athletics Award")
        self.assertEqual(rows[1003]["Awards"], "Honor Roll; Perfect Attendance; Arts Award")


if __name__ == "__main__":
    unittest.main()
