import sys
import unittest
from pathlib import Path

# Ensure src is on the path for imports
BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "src"
sys.path.insert(0, str(SRC))

from award_ceremony.rules_engine import (
    extract_level_parts,
    classify_grade_level,
    load_grade_criteria,
    build_level_index_mapping,
    normalize_level,
)


class TestGradeLevelClassification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.criteria = load_grade_criteria(str(BASE / "rules" / "grade_level_criteria.json"))
        # Build level index from Excel for page-index-based comparisons
        excel_file = BASE / "Levels_By_grade.xlsx"
        cls.level_index = build_level_index_mapping(str(excel_file))

    def test_extract_level_parts(self):
        """Test parsing level strings."""
        letter, num = extract_level_parts("F80")
        self.assertEqual(letter, "F")
        self.assertEqual(num, 80)

        letter, num = extract_level_parts("D35")
        self.assertEqual(letter, "D")
        self.assertEqual(num, 35)

        letter, num = extract_level_parts("2A80")
        self.assertEqual(letter, "2A")
        self.assertEqual(num, 80)

    def test_grade_6_math_dec_d35(self):
        """Test Grade 6 student studying D35 in December (expected F80 = 2 grades below)."""
        student_level = "D35"
        expected_level = "F80"

        # Test with letter hierarchy (fallback method)
        classification = classify_grade_level(
            student_level,
            expected_level,
            self.criteria,
            level_index=self.level_index.get("math"),
            subject="math",
        )
        self.assertEqual(classification, "Below")

    def test_grade_2_math_dec_b80(self):
        """Test Grade 2 student studying B80 in December (expected B80)."""
        student_level = "B80"
        expected_level = "B80"

        classification = classify_grade_level(
            student_level,
            expected_level,
            self.criteria,
            level_index=self.level_index.get("math"),
            subject="math",
        )
        self.assertEqual(classification, "KIS")

    def test_grade_2_math_dec_c100(self):
        """Test Grade 2 student studying C100 in December (expected B80)."""
        student_level = "C100"
        expected_level = "B80"

        classification = classify_grade_level(
            student_level,
            expected_level,
            self.criteria,
            level_index=self.level_index.get("math"),
            subject="math",
        )
        self.assertEqual(classification, "ASHR1")

    def test_grade_2_math_dec_2a40(self):
        """Test Grade 2 student studying 2A40 in December (expected B80)."""
        student_level = "2A40"
        expected_level = "B80"

        classification = classify_grade_level(
            student_level,
            expected_level,
            self.criteria,
            level_index=self.level_index.get("math"),
            subject="math",
        )
        self.assertEqual(classification, "Below")

    def test_page_index_based_classification_math(self):
        """Test classification using page_index from Excel for Math."""
        criteria = load_grade_criteria(str(BASE / "rules" / "grade_level_criteria.json"))
        
        # Build level index from Excel
        excel_file = BASE / "Levels_By_grade.xlsx"
        level_index = build_level_index_mapping(str(excel_file))
        
        # Math levels: D35=1660, F80=2080 (F80 > D35 in page_index)
        # So D35 should be BELOW F80
        student_level = "D35"
        expected_level = "F80"
        
        classification = classify_grade_level(
            student_level,
            expected_level,
            criteria,
            level_index=level_index.get("math"),
            subject="math"
        )
        self.assertEqual(classification, "Below")

    def test_page_index_based_classification_reading(self):
        """Test classification using page_index from Excel for Reading."""
        criteria = load_grade_criteria(str(BASE / "rules" / "grade_level_criteria.json"))
        
        # Build level index from Excel
        excel_file = BASE / "Levels_By_grade.xlsx"
        level_index = build_level_index_mapping(str(excel_file))
        
        # Reading: BI40=1640, DI40=2440 (DI40 > BI40 in page_index)
        # So BI40 should be BELOW DI40
        student_level = "BI40"
        expected_level = "DI40"
        
        classification = classify_grade_level(
            student_level,
            expected_level,
            criteria,
            level_index=level_index.get("reading"),
            subject="reading"
        )
        self.assertEqual(classification, "Below")

    def test_normalize_level_roman_numerals(self):
        """Test normalization of level strings with Roman numerals and spaces."""
        # Test CⅡ 40 (with special Roman numeral character and space)
        self.assertEqual(normalize_level("CⅡ 40"), "CII40")
        
        # Test C II 40 (with regular letters and spaces)
        self.assertEqual(normalize_level("C II 40"), "CII40")
        
        # Test CII 40 (with space)
        self.assertEqual(normalize_level("CII 40"), "CII40")
        
        # Test CII40 (already normalized)
        self.assertEqual(normalize_level("CII40"), "CII40")
        
        # Test other Roman numeral variants
        self.assertEqual(normalize_level("DⅠ 50"), "DI50")
        self.assertEqual(normalize_level("FⅢ 60"), "FIII60")
        
        # Test that extract_level_parts works with normalized input
        letter, num = extract_level_parts("CⅡ 40")
        self.assertEqual(letter, "CII")
        self.assertEqual(num, 40)

    def test_classify_grade_level_with_roman_numerals(self):
        """Test that classification works with different Roman numeral formats."""
        criteria = load_grade_criteria(str(BASE / "rules" / "grade_level_criteria.json"))
        
        # Test that different formats of CII 40 are treated the same
        # CII is at index 11 in reading_levels, CI is at index 10
        student_variants = ["CⅡ 40", "C II 40", "CII 40", "CII40"]
        expected_level = "CI40"
        
        for variant in student_variants:
            classification = classify_grade_level(
                variant,
                expected_level,
                criteria,
                subject="reading"
            )
            # CII is after CI in the hierarchy, so should be ABOVE
            self.assertEqual(
                classification, 
                "ABOVE GRADE LEVEL",
                f"Failed for variant: {variant}"
            )
        
        # Test the opposite: CI should be BELOW CII
        classification = classify_grade_level(
            "CⅠ 40",  # Roman numeral I
            "CII40",
            criteria,
            subject="reading"
        )
        self.assertEqual(classification, "BELOW GRADE LEVEL")


if __name__ == "__main__":
    unittest.main()
