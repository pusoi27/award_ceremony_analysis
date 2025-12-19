# Grade-Level Classification Summary

This document demonstrates the grade-level classification feature for the award ceremony analysis project.

## Classroom-Level Mapping (from Levels_By_grade.xlsx)

The `Levels_By_grade.xlsx` file defines expected worksheet levels for each grade, subject, and month. Here are key examples for **Math in December**:

| Grade Level | Expected Worksheet Level |
|-------------|--------------------------|
| Grade 12    | L80                      |
| Grade 11    | K80                      |
| Grade 10    | J80                      |
| Grade 9     | I80                      |
| Grade 8     | H80                      |
| Grade 7     | G80                      |
| Grade 6     | F80                      |
| Grade 5     | E80                      |
| Grade 4     | D80                      |
| Grade 3     | C80                      |
| Grade 2     | B80                      |
| Grade 1     | A80                      |
| Kindergarten| 2A80                     |
| PK1         | 4A160                    |
| PK2         | 6A160                    |

## Classification Examples

### Example 1: Grade 6 Student with D35
- **Student Grade**: Grade 6
- **Expected Level**: F80 (Grade 6)
- **Actual Worksheet**: D35 (Grade 4 level)
- **Classification**: **BELOW GRADE LEVEL**
- **Interpretation**: The student is 2 grades behind expected level; needs support

### Example 2: Grade 2 Student with B80
- **Student Grade**: Grade 2
- **Expected Level**: B80 (Grade 2)
- **Actual Worksheet**: B80
- **Classification**: **AT GRADE LEVEL**
- **Interpretation**: Student is working at appropriate level

### Example 3: Grade 2 Student with C100
- **Student Grade**: Grade 2
- **Expected Level**: B80 (Grade 2)
- **Actual Worksheet**: C100 (Grade 3 level)
- **Classification**: **ABOVE GRADE LEVEL**
- **Interpretation**: Student is 1 grade ahead; showing acceleration

### Example 4: Grade 2 Student with 2A40
- **Student Grade**: Grade 2
- **Expected Level**: B80 (Grade 2)
- **Actual Worksheet**: 2A40 (Kindergarten level)
- **Classification**: **BELOW GRADE LEVEL**
- **Interpretation**: Student is significantly behind (3+ grades); needs intensive support

## How the Classification Works

1. **Parse Level Format**: Extract the letter prefix and numeric value
   - `F80` → Letter: `F`, Number: `80`
   - `D35` → Letter: `D`, Number: `35`
   - `2A40` → Letter: `2A`, Number: `40`

2. **Letter Hierarchy**: Compare letters using this ordering
   ```
   L > K > J > I > H > G > F > E > D > C > B > A > 2A > 3A > 4A > 5A > 6A
   ```
   (Left side = more advanced; Right side = less advanced)

3. **Classification Rules**:
   - If student letter is **earlier** in hierarchy than expected → **ABOVE GRADE LEVEL**
   - If student letter is **later** in hierarchy than expected → **BELOW GRADE LEVEL**
   - If student letter equals expected:
     - If student number ≥ expected number → **AT OR ABOVE GRADE LEVEL**
     - Otherwise → **BELOW GRADE LEVEL**

## Integration with Award System

The classification can be combined with the award rules system to create awards such as:
- "Advanced Learner Award" for students consistently ABOVE GRADE LEVEL
- "Grade Level Mastery" for students AT GRADE LEVEL with high achievement scores
- "Additional Support" flag for students BELOW GRADE LEVEL

Example award rule (in `rules/rules_sample.json`):
```json
{
  "name": "Advanced Learner",
  "conditions": [
    {"field": "GradeLevel_Classification", "op": "==", "value": "ABOVE GRADE LEVEL"},
    {"field": "GPA", "op": ">=", "value": 3.5}
  ]
}
```

## Testing

All classification logic is tested in `tests/test_grade_level_classification.py`:

```bash
python -m unittest tests/test_grade_level_classification.py -v
```

Expected output:
- ✓ test_extract_level_parts
- ✓ test_grade_6_math_dec_d35
- ✓ test_grade_2_math_dec_b80
- ✓ test_grade_2_math_dec_c100
- ✓ test_grade_2_math_dec_2a40
