# Page Index-Based Level Classification

## Overview

The grade-level classification system now uses **page_index values from the Excel file** to determine the absolute ordering of worksheet levels. This provides more accurate and data-driven classification than the previous letter-hierarchy approach.

## How It Works

### Data Structure
The `Levels_By_grade.xlsx` file contains a `page_index` column that represents the absolute progression of worksheet difficulty:

```
Subject | Grade   | Month | Level | Page_Index
--------|---------|-------|-------|----------
math    | Grade 6 | Dec   | F80   | 2080
math    | Grade 4 | Dec   | D80   | 1680
reading | Grade 2 | Dec   | AI40  | 1240
reading | Grade 3 | Dec   | BI40  | 1640
```

### Ordering Principle
- **Lower page_index = Less advanced / Earlier in sequence**
- **Higher page_index = More advanced / Later in sequence**

For Math: 6A40 (40) → ... → D80 (1680) → F80 (2080) → ... → L200 (3400)
For Reading: 7A40 (40) → ... → AI40 (1240) → BI40 (1640) → ... → L200 (5400)

## Level Comparison Examples

### Example 1: Grade 6 Student with D35 (Math)
```
D35 page_index = 1660
F80 page_index = 2080 (expected for Grade 6)

1660 < 2080 → D35 is LESS ADVANCED → BELOW GRADE LEVEL ✓
```

### Example 2: Grade 2 Student with C100 (Math)
```
C100 page_index = 1500
B80 page_index = 1280 (expected for Grade 2)

1500 > 1280 → C100 is MORE ADVANCED → ABOVE GRADE LEVEL ✓
```

### Example 3: Grade 2 Student with B80 (Math)
```
B80 page_index = 1280
B80 page_index = 1280 (expected for Grade 2)

1280 = 1280 → Same level → AT GRADE LEVEL ✓
```

## Implementation Details

### Functions

#### `build_level_index_mapping(levels_excel)`
Builds a mapping of level codes to page_index values for each subject:

```python
{
    "math": {
        "6A40": 40,
        "6A80": 80,
        ...
        "D80": 1680,
        "D35": 1660,
        "F80": 2080,
        ...
        "L200": 3400
    },
    "reading": {
        "7A40": 40,
        ...
        "AI40": 1240,
        "BI40": 1640,
        ...
    }
}
```

#### `classify_grade_level(student_level, expected_level, letter_order, level_index, subject)`
Uses page_index comparison when available:

1. If `level_index` is provided and contains both levels:
   - Compare page_index values directly
   - ABOVE = student_index > expected_index
   - BELOW = student_index < expected_index
   - AT = student_index == expected_index

2. If page_index not available:
   - Falls back to letter hierarchy comparison

## Subject-Specific Indexing

The system maintains separate page_index mappings for each subject:

- **Math**: 150 unique levels, page_index range 40–3400
- **Reading**: 150 unique levels, page_index range 40–5400

This allows accurate classification regardless of subject, since each subject has its own progression.

## Integration with Process Awards

When `process_awards()` is called with `levels_excel`:

```python
process_awards(
    students_csv="students.csv",
    rules_json="rules.json",
    grade_criteria_json="grade_level_criteria.json",
    levels_excel="Levels_By_grade.xlsx"
)
```

The function:
1. Builds the level_index from the Excel file
2. For each student, looks up their expected level from (Grade, Subject, Month)
3. Compares student's actual level vs expected using page_index
4. Outputs GradeLevel_Classification column with ABOVE/AT/BELOW

## Advantages Over Letter Hierarchy

| Aspect | Letter Hierarchy | Page Index |
|--------|-----------------|-----------|
| **Data-driven** | Manual definition | From Excel file |
| **Accuracy** | Hardcoded | Exact from data |
| **Flexibility** | Fixed hierarchy | Easy to update |
| **Subject-aware** | Single hierarchy | Separate per subject |
| **Customizable** | Requires code change | Change Excel, automatic |

## Testing

All page_index-based classification is tested:

```bash
✓ test_page_index_based_classification_math
  - D35 vs F80 (1660 < 2080) → BELOW GRADE LEVEL

✓ test_page_index_based_classification_reading
  - BI40 vs DI40 (1640 < 2440) → BELOW GRADE LEVEL
```

## Backward Compatibility

The system remains backward compatible:
- If `level_index` is not provided, falls back to letter hierarchy
- Existing code using letter_order still works
- No breaking changes to API

## Performance

- Level index building: O(n) where n = number of rows in Excel
- Classification lookup: O(1) dictionary lookup
- Minimal overhead, efficient caching possible

## Future Enhancements

1. **Cache level_index** in memory after first load
2. **Dynamic level ranges** - detect levels automatically from data
3. **Subject-specific rules** - different thresholds per subject
4. **Grade progression tracking** - visualize student advancement over time
