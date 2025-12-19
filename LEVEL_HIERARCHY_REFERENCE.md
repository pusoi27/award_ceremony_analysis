# Level Hierarchy Reference

**Established Criteria (Permanent)** - December 18, 2025

## Subject Level Progressions

### Reading Levels (Lowest to Highest)
```
7A < 6A < 5A < 4A < 3A < 2A < AI < AII < BI < BII < CI < CII < DI < DII < EI < EII < FI < FII < GI < GII < HI < HII < II < III < J < K < L
```

**Index Order:** 0 to 26 (27 unique levels)

### Math Levels (Lowest to Highest)
```
6A < 5A < 4A < 3A < 2A < A < B < C < D < E < F < G < H < I < J < K < L
```

**Index Order:** 0 to 16 (17 unique levels)

## Implementation Details

### Hierarchy Usage

1. **Primary Method:** Page_index from `Levels_By_grade.xlsx`
   - More accurate for data-driven comparison
   - Uses actual worksheet progression indices
   - Fallback to hierarchy when page_index unavailable

2. **Fallback Method:** Level Hierarchy
   - Uses the hierarchy defined above
   - Supports numeric suffixes (e.g., B80, D35) with interpolation
   - Handles missing levels through interpolation

### Missing Level Interpolation

When a level is not in `Levels_By_grade.xlsx`, the system interpolates:

**Example:** If 2A100 is not found but 2A80 and 2A120 exist
- Extract letter (2A) and number (100)
- Find adjacent known levels: 2A80 (index 0) and 2A120 (index 2)
- Interpolate: 2A100 ≈ index 1

**Example with Numeric Suffix:** If B80 is not found but B exists
- Extract letter (B) and number (80)
- Match letter B in hierarchy (index 6 for math)
- Return hierarchy index for B

## Classification Logic

```python
def classify_grade_level(
    student_level,        # Level student is reading/studying
    expected_level,       # Level expected for their grade
    grade_criteria,       # Contains both hierarchies
    level_index=None,     # page_index mapping from Excel
    subject=None          # 'math' or 'reading'
):
    # Returns: 'ABOVE GRADE LEVEL', 'AT GRADE LEVEL', or 'BELOW GRADE LEVEL'
```

### Comparison Rules

**Using page_index (Primary):**
- If student_index > expected_index → "ABOVE GRADE LEVEL"
- If student_index < expected_index → "BELOW GRADE LEVEL"
- If student_index == expected_index → "AT GRADE LEVEL"

**Using Hierarchy (Fallback):**
- Higher index in hierarchy = more advanced
- Same rules apply as page_index

## Test Coverage

All 9 tests passing (100%):

✅ Extract level parts (parsing)
✅ Grade 6 math: D35 vs F80 (letter hierarchy)
✅ Grade 2 math: B80 vs B80 (same level)
✅ Grade 2 math: C100 vs B80 (above)
✅ Grade 2 math: 2A40 vs B80 (below)
✅ Page_index math: D35 vs F80
✅ Page_index reading: BI40 vs DI40
✅ Full pipeline integration
✅ Sample awards processing

## Configuration File

Location: `rules/grade_level_criteria.json`

```json
{
  "reading_levels": [
    "7A", "6A", "5A", "4A", "3A", "2A", 
    "AI", "AII", "BI", "BII", "CI", "CII", 
    "DI", "DII", "EI", "EII", "FI", "FII", 
    "GI", "GII", "HI", "HII", "II", "III", 
    "J", "K", "L"
  ],
  "math_levels": [
    "6A", "5A", "4A", "3A", "2A", 
    "A", "B", "C", "D", "E", "F", "G", "H", 
    "I", "J", "K", "L"
  ]
}
```

## Usage in Future Analysis

This hierarchy is now the established criterion for all grade-level classifications. When processing student data:

1. **Check page_index first** (from Excel) - most accurate
2. **Fall back to hierarchy** - if level not in Excel data
3. **Interpolate missing levels** - for levels with numeric suffixes not in data
4. **Support subject-specific hierarchies** - math and reading have different level sequences

## Examples

### Example 1: Grade 1 Reading Student
- Expected Level: AI160 (page_index: 1360)
- Student At: 2A160 (page_index: 1160)
- Comparison: 1160 < 1360 → **BELOW GRADE LEVEL**

### Example 2: Grade 6 Math Student
- Expected Level: F80 (math hierarchy index: 10)
- Student At: D35 (math hierarchy index: 8)
- Comparison: 8 < 10 → **BELOW GRADE LEVEL**

### Example 3: Missing Level Interpolation
- Expected Level: AI160 (exists)
- Student At: AI200 (not in Excel, but can interpolate)
- AI and AII exist with indices → interpolate position for AI200
- Compare indices → classification result

---

**Status:** ✅ IMPLEMENTED AND TESTED
**Last Updated:** December 18, 2025
