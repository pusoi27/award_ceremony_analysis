# award_ceremony_analysis

Determine which awards each student should receive by reading two CSV files (students + activities), applying configurable rules, and writing an output CSV.

## Folder structure

- `src/award_ceremony/` — core logic and CLI
- `data/` — sample input CSVs and default output location
- `rules/` — sample JSON rules file
- `tests/` — basic unit tests

## Inputs

Sample files are provided:

- `data/students_sample.csv` — columns: `StudentID, Name, GPA, Attendance`
- `data/activities_sample.csv` — columns: `StudentID, SportsScore, MusicScore`

You can replace these with your real files. Ensure both CSVs share a common identifier (default: `StudentID`).

## Rules

Rules are defined in `rules/rules_sample.json`. Each award has a name and a list of conditions. Conditions compare a field (from either CSV after merging) with a value using an operator. Supported operators: `==, !=, >, >=, <, <=`, plus `exists` (field is present and non-null).

Example (abbreviated):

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

## How to run

1) Install dependencies (only needed once):

```bash
pip install -r requirements.txt
```

2) Run the CLI with sample data:

```bash
python main.py --students data/students_sample.csv --activities data/activities_sample.csv --rules rules/rules_sample.json --output data/awards_output.csv
```

The output CSV will contain `StudentID`, `Name` (if present), and a semicolon-separated `Awards` column.

3) **NEW: Run with grade-level classification** (requires student CSV with Grade, Subject, Month, WorksheetLevel columns):

```bash
python main.py \
  --students data/students_with_levels.csv \
  --rules rules/rules_sample.json \
  --grade-criteria rules/grade_level_criteria.json \
  --levels-excel Levels_By_grade.xlsx \
  --output data/awards_with_levels.csv
```

This will add a `GradeLevel_Classification` column indicating whether each student is studying at, above, or below their expected grade level.

## Tests

Run the basic unit test:

```bash
python -m unittest tests/test_rules_engine.py
```

## Customizing

- Update `rules/rules_sample.json` with your awards and conditions.
- Change `id_field` or `name_field` to match your CSV headers.
- Add more fields to your CSVs; any columns present after merge can be referenced in rule conditions.

## Notes

- If the activities CSV has multiple rows per student, it is aggregated to one row per student using `max` for numeric columns and `first` for non-numeric.
- This project uses a simple, transparent rule format; if you need more complex logic (like per-activity thresholds), we can extend the rules schema.

## Grade-Level Classification

The project includes an optional grade-level classification feature that determines whether a student is studying at, above, or below their expected grade level based on worksheet assignments.

### How it works

The system uses **page_index values from Levels_By_grade.xlsx** for accurate, data-driven level comparison:

1. **Expected level lookup**: Uses `Levels_By_grade.xlsx` to get expected worksheet level for each student's grade, subject, and month.
   - Example: Grade 6 Math in December → expected level **F80** (page_index=2080)
   
2. **Level comparison**: Compares student's worksheet level against expected using page_index
   - Lower page_index = less advanced
   - Higher page_index = more advanced
   - Example: D35 (page_index=1660) < F80 (page_index=2080)

3. **Classification**:
   - **ABOVE GRADE LEVEL**: Student worksheet has higher page_index (more advanced)
   - **AT GRADE LEVEL**: Student worksheet has same page_index
   - **BELOW GRADE LEVEL**: Student worksheet has lower page_index (less advanced)

### Example

- Grade 2 expected in Dec: **B80** (page_index=1280)
  - Student studying **B80** → AT GRADE LEVEL
  - Student studying **C100** (page_index=1500) → ABOVE GRADE LEVEL
  - Student studying **2A40** (page_index=840) → BELOW GRADE LEVEL

### Using the feature

To enable grade-level classification in your CSV output, pass the Excel file and criteria file:

```bash
python main.py \
  --students data/students_sample.csv \
  --activities data/activities_sample.csv \
  --rules rules/rules_sample.json \
  --grade-criteria rules/grade_level_criteria.json \
  --levels-excel Levels_By_grade.xlsx \
  --output data/awards_output.csv
```

Your student CSV must include the following columns for classification to work:
- `Grade` (e.g., "Grade 6", "Grade 2")
- `Subject` (e.g., "math", "reading")
- `Month` (e.g., "Dec", "Sept")
- `WorksheetLevel` (e.g., "F80", "D35", "2A40")

The output CSV will include a `GradeLevel_Classification` column with the classification for each student.
