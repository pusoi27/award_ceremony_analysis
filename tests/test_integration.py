import sys
import unittest
from pathlib import Path
import pandas as pd

# Ensure src is on the path for imports
BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "src"
sys.path.insert(0, str(SRC))

from award_ceremony.rules_engine import process_awards


class TestGradeLevelIntegration(unittest.TestCase):
    def test_full_pipeline_with_grade_levels(self):
        """Test the complete pipeline with grade-level classification."""
        base = BASE
        students = base / "data" / "students_with_levels.csv"
        rules = base / "rules" / "rules_sample.json"
        grade_criteria = base / "rules" / "grade_level_criteria.json"
        levels_excel = base / "Levels_By_grade.xlsx"

        # Run the full process
        df = process_awards(
            str(students),
            activities_csv=None,
            rules_json=str(rules),
            grade_criteria_json=str(grade_criteria),
            levels_excel=str(levels_excel),
        )

        # Verify output has expected columns
        self.assertIn("StudentID", df.columns)
        self.assertIn("GradeLevel_Classification", df.columns)

        # Verify classifications match expectations
        rows = {row["StudentID"]: row for _, row in df.iterrows()}

        # Alice (Grade 6, D35) -> BELOW GRADE LEVEL
        self.assertEqual(rows[1]["GradeLevel_Classification"], "BELOW GRADE LEVEL")

        # Bob (Grade 2, B80) -> AT GRADE LEVEL (using page_index comparison now)
        self.assertEqual(rows[2]["GradeLevel_Classification"], "AT GRADE LEVEL")

        # Charlie (Grade 2, C100) -> ABOVE GRADE LEVEL
        self.assertEqual(rows[3]["GradeLevel_Classification"], "ABOVE GRADE LEVEL")

        # Diana (Grade 2, 2A40) -> BELOW GRADE LEVEL
        self.assertEqual(rows[4]["GradeLevel_Classification"], "BELOW GRADE LEVEL")


if __name__ == "__main__":
    unittest.main()
