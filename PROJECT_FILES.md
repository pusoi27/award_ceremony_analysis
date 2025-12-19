# Project Structure & Files

## 📂 Root Directory Files

- **`main.py`** – Entry point; sets up Python path and runs the CLI
- **`requirements.txt`** – Dependencies (pandas>=2.0, openpyxl for Excel reading)
- **`README.md`** – Usage guide, features, customization
- **`GRADE_LEVEL_CLASSIFICATION.md`** – Detailed grade-level feature documentation
- **`IMPLEMENTATION_SUMMARY.md`** – Summary of the grade-level implementation
- **`Levels_By_grade.xlsx`** – Grade-to-worksheet mapping data

## 📁 src/award_ceremony/ – Core Logic

- **`__init__.py`** – Package marker
- **`rules_engine.py`** – Core logic
  - `load_rules()` – Load JSON rules
  - `load_grade_criteria()` – Load JSON grade criteria
  - `extract_level_parts()` – Parse "F80" → ("F", 80)
  - `classify_grade_level()` – Compare student vs expected level
  - `merge_datasets()` – Combine students + activities CSVs
  - `evaluate_awards()` – Check conditions and determine awards
  - `process_awards()` – Main processing function
  
- **`main.py`** – CLI wrapper
  - `parse_args()` – Command-line argument parser
  - `main()` – Run the pipeline

## 📁 data/ – Input & Output Files

- **`students_sample.csv`** – Sample: StudentID, Name, GPA, Attendance
- **`activities_sample.csv`** – Sample: StudentID, SportsScore, MusicScore
- **`students_with_levels.csv`** – Sample with grade-level data: StudentID, Name, Grade, Subject, Month, WorksheetLevel, GPA
- **`awards_output.csv`** – Output from basic sample run
- **`awards_with_levels.csv`** – Output with grade-level classification

## 📁 rules/ – Configuration Files

- **`rules_sample.json`** – Award definitions
  ```json
  {
    "id_field": "StudentID",
    "name_field": "Name",
    "awards": [
      {
        "name": "Honor Roll",
        "conditions": [
          {"field": "GPA", "op": ">=", "value": 3.5},
          {"field": "Attendance", "op": ">=", "value": 95}
        ]
      }
    ]
  }
  ```

- **`grade_level_criteria.json`** – Letter hierarchy for worksheet levels
  ```json
  {
    "letter_order": {
      "L": 0, "K": 1, ..., "6A": 16
    }
  }
  ```

## 📁 tests/ – Unit & Integration Tests

- **`test_rules_engine.py`** – Basic award determination tests (1 test)
- **`test_grade_level_classification.py`** – Grade-level classification tests (5 tests)
  - test_extract_level_parts
  - test_grade_6_math_dec_d35
  - test_grade_2_math_dec_b80
  - test_grade_2_math_dec_c100
  - test_grade_2_math_dec_2a40
  
- **`test_integration.py`** – End-to-end pipeline test (1 test)
  - test_full_pipeline_with_grade_levels

**Total: 7 tests, all passing ✅**

## 🔄 Workflow

```
Input CSVs
   ↓
rules_engine.py:process_awards()
   ├─ Merge students + activities
   ├─ Evaluate award rules (against GPA, Attendance, etc.)
   ├─ Load levels Excel mapping
   ├─ Classify each student's worksheet level
   └─ Generate output CSV
   ↓
Output CSV (StudentID, Name, Awards, GradeLevel_Classification)
```

## 📊 Column Requirements

### Input: students_sample.csv
- StudentID (required)
- Name (optional, if configured in rules)
- Any columns referenced in award conditions (e.g., GPA, Attendance)

### Input: students_with_levels.csv (for grade classification)
- StudentID (required)
- Grade (e.g., "Grade 6", "Grade 2")
- Subject (e.g., "math", "reading")
- Month (e.g., "Dec", "Sept")
- WorksheetLevel (e.g., "D35", "F80", "2A40")
- Any columns for awards (e.g., GPA)

### Input: Levels_By_grade.xlsx
- Sheet: "link_table"
- Columns: subject, grade, month, level, page_index
- One row per (grade, subject, month) combination

### Output: awards_output.csv
- StudentID
- Name (if configured)
- Awards (semicolon-separated list)
- GradeLevel_Classification (if grade criteria provided)

## 🚀 Running the Project

### Basic run (awards only)
```bash
python main.py \
  --students data/students_sample.csv \
  --activities data/activities_sample.csv \
  --rules rules/rules_sample.json \
  --output data/awards_output.csv
```

### Full run (with grade-level classification)
```bash
python main.py \
  --students data/students_with_levels.csv \
  --rules rules/rules_sample.json \
  --grade-criteria rules/grade_level_criteria.json \
  --levels-excel Levels_By_grade.xlsx \
  --output data/awards_with_levels.csv
```

### Run all tests
```bash
python -m unittest discover tests -v
```

## ✅ Features

- ✅ CSV reading & merging
- ✅ Configurable award rules (JSON)
- ✅ Rule conditions: ==, !=, >, >=, <, <=, exists
- ✅ Grade-level classification (NEW)
- ✅ Worksheet level hierarchy parsing
- ✅ Full test coverage
- ✅ CLI with flexible arguments
- ✅ Backward compatible

## 📝 Notes

- If activities CSV has multiple rows per student, they're aggregated using max for numbers, first for text
- Grade classification is optional; works independently of awards
- All code is Python 3.13+ compatible
- No external databases; everything file-based (CSVs, JSONs, Excel)
