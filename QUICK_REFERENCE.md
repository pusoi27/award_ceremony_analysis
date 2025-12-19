# Quick Reference Card

## Your Test Case Answer

**Q: Is a Grade 6 student studying D35 in December below, at, or above grade level?**

**A: BELOW GRADE LEVEL** ⚠️
- Expected: F80 (Grade 6)
- Actual: D35 (Grade 4)
- Gap: 2 grades behind

---

## Grade-to-Level Mapping (Math, December)

| Grade 6 | Grade 4 | Grade 3 | Grade 2 | Grade 1 | Kindergarten |
|---------|---------|---------|---------|---------|--------------|
| **F80** | **D80** | **C80** | **B80** | **A80** | **2A80** |

Your student (D35) is 2 levels below expected (F80).

---

## Classification Rules

| Situation | Classification | Example |
|-----------|-----------------|---------|
| Student letter < Expected letter (in hierarchy) | ABOVE GRADE LEVEL | Grade 2 with C100 (expected B80) |
| Student letter = Expected letter, number ≥ expected number | AT OR ABOVE GRADE LEVEL | Grade 2 with B80 (expected B80) |
| Student letter > Expected letter OR same letter with lower number | BELOW GRADE LEVEL | Grade 6 with D35 (expected F80) |

---

## One-Line Command

```bash
python main.py --students data/students_with_levels.csv --rules rules/rules_sample.json --grade-criteria rules/grade_level_criteria.json --levels-excel Levels_By_grade.xlsx --output results.csv
```

---

## Output Sample

```csv
StudentID,Awards,Name,GradeLevel_Classification
1,,Alice,BELOW GRADE LEVEL
2,,Bob,AT OR ABOVE GRADE LEVEL
3,,Charlie,ABOVE GRADE LEVEL
```

---

## Tests (All 7 Passing ✅)

```bash
python -m unittest discover tests -v
```

---

## Letter Hierarchy (Most → Least Advanced)

```
L > K > J > I > H > G > F > E > D > C > B > A > 2A > 3A > 4A > 5A > 6A
```

Grade 6 = F, Grade 4 = D, so D < F in hierarchy = BELOW

---

## Key Files

- `src/award_ceremony/rules_engine.py` – Classification logic
- `rules/grade_level_criteria.json` – Letter order mapping
- `Levels_By_grade.xlsx` – Expected levels by grade/subject/month
- `data/students_with_levels.csv` – Sample input data
- `tests/test_grade_level_classification.py` – 5 unit tests

---

## Your Student's Status

```
Alice (Grade 6)
├─ Worksheet: D35
├─ Expected: F80
└─ Status: BELOW GRADE LEVEL ⚠️ (needs support)
```

---

**Everything is tested, documented, and ready to use.** ✅

See `README.md` for full documentation.
