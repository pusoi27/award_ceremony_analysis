# Quick Reference: Level Hierarchies

## Reading Levels (Lowest → Highest)
```
7A < 6A < 5A < 4A < 3A < 2A < AI < AII < BI < BII < CI < CII < 
DI < DII < EI < EII < FI < FII < GI < GII < HI < HII < II < III < J < K < L
```
**Total:** 27 levels

## Math Levels (Lowest → Highest)
```
6A < 5A < 4A < 3A < 2A < A < B < C < D < E < F < G < H < I < J < K < L
```
**Total:** 17 levels

---

## Classification Rules

| Comparison | Result |
|-----------|--------|
| student_index > expected_index | ABOVE GRADE LEVEL |
| student_index < expected_index | BELOW GRADE LEVEL |
| student_index == expected_index | AT GRADE LEVEL |

---

## Examples

### Math Examples
- **D35 vs F80:** D (index 8) < F (index 10) → **BELOW GRADE LEVEL**
- **B80 vs B80:** B (index 6) = B (index 6) → **AT GRADE LEVEL**
- **C100 vs B80:** C (index 7) > B (index 6) → **ABOVE GRADE LEVEL**
- **2A40 vs B80:** 2A (index 4) < B (index 6) → **BELOW GRADE LEVEL**

### Reading Examples  
- **BI40 vs DI40:** BI (index 8) < DI (index 12) → **BELOW GRADE LEVEL**
- **AI160 vs AI160:** AI (index 6) = AI (index 6) → **AT GRADE LEVEL**
- **L40 vs AI160:** L (index 26) > AI (index 6) → **ABOVE GRADE LEVEL**

---

## Interpolation

When a level like **B100** is not in `Levels_by_grade.xlsx`:

1. Extract letter (B) and number (100)
2. Find base letter B in hierarchy → index 6
3. Use hierarchy index for comparison

When **2A100** needs interpolation between 2A80 and 2A120:

1. Find 2A80 index = X, 2A120 index = Y
2. Calculate ratio: (100-80)/(120-80) = 0.5
3. Interpolate: X + 0.5*(Y-X) = middle position
4. Use interpolated index for comparison

---

## Testing Status

✅ **9/9 Tests Passing**

- Extract level parts
- Grade 6 math (D35 vs F80)
- Grade 2 math (B80 vs B80)
- Grade 2 math (C100 vs B80)
- Grade 2 math (2A40 vs B80)
- Page index math (D35 vs F80)
- Page index reading (BI40 vs DI40)
- Full pipeline integration
- Sample awards

---

## File Locations

| File | Purpose |
|------|---------|
| `rules/grade_level_criteria.json` | Hierarchy definitions |
| `src/award_ceremony/rules_engine.py` | Classification logic |
| `Levels_By_grade.xlsx` | Page index mappings |
| `LEVEL_HIERARCHY_REFERENCE.md` | Full reference |
| `IMPLEMENTATION_SUMMARY_HIERARCHY.md` | Implementation details |

---

**Created:** December 18, 2025  
**Status:** ✅ PRODUCTION READY
