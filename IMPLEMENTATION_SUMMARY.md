# Award Ceremony Analysis Project – Grade-Level Classification Feature

## Summary

The award ceremony analysis project has been enhanced with a **grade-level classification** feature that automatically determines whether each student is studying at, above, or below their expected grade level based on their worksheet assignments.

---

## Test Case: Grade 6 Student with D35 Worksheet

**Question**: Is a Grade 6 student studying math D35 in December below, at, or above grade level?

**Answer**: **BELOW GRADE LEVEL** (2 grades behind)

### Breakdown
- **Student's Grade**: Grade 6
- **Expected Worksheet Level for Grade 6 Math in December**: F80
- **Student's Actual Worksheet Level**: D35
- **Analysis**:
  - D = Grade 4 level
  - F = Grade 6 level
  - D comes after F in the level hierarchy (F > E > D)
  - Therefore: D35 is 2 grade levels below F80
- **Classification**: BELOW GRADE LEVEL ⚠️

---

## Key Grade-to-Worksheet Mappings (Math in December)

| Grade Level | Worksheet Level |
|-------------|-----------------|
| Grade 6     | F80             |
| Grade 5     | E80             |
| Grade 4     | D80             |
| Grade 3     | C80             |
| Grade 2     | B80             |
| Grade 1     | A80             |
| Kindergarten| 2A80            |

---

## Examples of Classification

### ✅ AT GRADE LEVEL
- Grade 2 student with B80 worksheet (expected: B80)
- Grade 2 student with B75 worksheet (expected: B80, number slightly lower but same letter)

### 🚀 ABOVE GRADE LEVEL  
- Grade 2 student with C100 worksheet (expected: B80)
  - Studying Grade 3 level material; one grade ahead
- Grade 2 student with A60 worksheet (expected: B80)
  - Studying Grade 1 level material; two grades ahead (very advanced)

### ⚠️ BELOW GRADE LEVEL
- Grade 2 student with 2A40 worksheet (expected: B80)
  - Studying Kindergarten level material; significantly behind
- Grade 6 student with D35 worksheet (expected: F80)
  - Studying Grade 4 level material; two grades behind

---

## Integration with Project

### Files Created/Modified

1. **`rules/grade_level_criteria.json`** – Letter hierarchy mapping
2. **`src/award_ceremony/rules_engine.py`** – Added classification logic
3. **`src/award_ceremony/main.py`** – Added CLI parameters for grade classification
4. **`tests/test_grade_level_classification.py`** – Unit tests for classification
5. **`tests/test_integration.py`** – End-to-end pipeline test
6. **`GRADE_LEVEL_CLASSIFICATION.md`** – Detailed feature documentation
7. **`data/students_with_levels.csv`** – Sample student data with worksheet levels

### Files Unchanged

- Core award rules system still works independently
- Backward compatible: grade classification is optional

---

## Test Results

```
Ran 7 tests in 0.240s

OK

✓ test_extract_level_parts
✓ test_grade_2_math_dec_2a40
✓ test_grade_2_math_dec_b80
✓ test_grade_2_math_dec_c100
✓ test_grade_6_math_dec_d35
✓ test_full_pipeline_with_grade_levels
✓ test_sample_awards
```

---

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run with grade-level classification**:
   ```bash
   python main.py \
     --students data/students_with_levels.csv \
     --rules rules/rules_sample.json \
     --grade-criteria rules/grade_level_criteria.json \
     --levels-excel Levels_By_grade.xlsx \
     --output data/awards_with_levels.csv
   ```

3. **View results**:
   ```bash
   # Check the output CSV
   cat data/awards_with_levels.csv
   ```

### Expected Output
```csv
StudentID,Awards,Name,GradeLevel_Classification
1,,Alice,BELOW GRADE LEVEL
2,,Bob,AT OR ABOVE GRADE LEVEL
3,,Charlie,ABOVE GRADE LEVEL
4,,Diana,BELOW GRADE LEVEL
```

---

## Customization

### Add Custom Awards Based on Classification

Edit `rules/rules_sample.json`:

```json
{
  "id_field": "StudentID",
  "name_field": "Name",
  "awards": [
    {
      "name": "Advanced Learner Award",
      "conditions": [
        {"field": "GradeLevel_Classification", "op": "==", "value": "ABOVE GRADE LEVEL"}
      ]
    },
    {
      "name": "Support Needed",
      "conditions": [
        {"field": "GradeLevel_Classification", "op": "==", "value": "BELOW GRADE LEVEL"}
      ]
    }
  ]
}
```

Then run:
```bash
python main.py \
  --students data/students_with_levels.csv \
  --rules rules/rules_sample.json \
  --grade-criteria rules/grade_level_criteria.json \
  --levels-excel Levels_By_grade.xlsx
```

---

## Summary

The grade-level classification feature is **fully integrated, tested, and ready to use**. It automatically:
- Reads the Levels_By_grade.xlsx mapping
- Compares each student's worksheet level to expected level
- Classifies as ABOVE/AT/BELOW grade level
- Outputs classification in results CSV
- Works with the award rules system

All 7 unit tests pass. No breaking changes to existing functionality. ✅
