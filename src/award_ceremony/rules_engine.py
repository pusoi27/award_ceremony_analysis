from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Callable, Optional

import pandas as pd


OPERATORS: Dict[str, Callable[[Any, Any], bool]] = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: (a is not None and b is not None and a > b),
    ">=": lambda a, b: (a is not None and b is not None and a >= b),
    "<": lambda a, b: (a is not None and b is not None and a < b),
    "<=": lambda a, b: (a is not None and b is not None and a <= b),
}


def _safe_get(row: pd.Series, field: str) -> Any:
    try:
        val = row.get(field, None)
        # Normalize pandas NaN to None for comparisons
        if pd.isna(val):
            return None
        return val
    except Exception:
        return None


def load_rules(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_grade_criteria(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_level_index_mapping(levels_excel: Optional[str]) -> Dict[str, Dict[str, int]]:
    """
    Build a mapping of (subject, level) -> page_index from the Excel file.
    The page_index represents the absolute ordering from lowest (beginning) to highest (advanced).
    Returns: {"math": {"D80": 1680, "F80": 2080, ...}, "reading": {...}}
    """
    level_index = {}
    if not levels_excel:
        return level_index
    
    try:
        levels_df = pd.read_excel(levels_excel, sheet_name="link_table")
        # Group by subject and create a mapping of level -> page_index
        for subject in levels_df["subject"].unique():
            subject_data = levels_df[levels_df["subject"] == subject]
            level_mapping = {}
            for _, row in subject_data.iterrows():
                level = row["level"]
                page_index = row["page_index"]
                # Only store if not already present (take the first occurrence)
                if level not in level_mapping:
                    level_mapping[level] = page_index
            level_index[subject] = level_mapping
    except Exception as e:
        print(f"Warning: Could not build level index mapping: {e}")
    
    return level_index


def extract_level_parts(level_str: Optional[str]) -> tuple[Optional[str], Optional[int]]:
    """
    Extract letter prefix and numeric value from level strings like 'F80', 'D35', '2A80'.
    Returns (letter_part, numeric_part) or (None, None) if parsing fails.
    """
    if level_str is None:
        return None, None
    match = re.match(r'^([A-Z0-9]+?)(\d+)$', str(level_str).strip())
    if match:
        return match.group(1), int(match.group(2))
    return None, None


def build_letter_order_from_criteria(grade_criteria: Dict[str, Any], subject: Optional[str] = None) -> Dict[str, int]:
    """
    Build letter_order dictionary from grade_criteria lists.
    Maps each level string to its position index (0=lowest, n=highest).
    If subject is provided, uses subject-specific list; otherwise tries to infer.
    """
    letter_order = {}
    
    if subject == "reading" and "reading_levels" in grade_criteria:
        levels = grade_criteria["reading_levels"]
    elif subject == "math" and "math_levels" in grade_criteria:
        levels = grade_criteria["math_levels"]
    elif "reading_levels" in grade_criteria:
        # Default to reading if not specified
        levels = grade_criteria["reading_levels"]
    else:
        # Fallback: build from available keys
        levels = []
    
    for i, level in enumerate(levels):
        letter_order[level] = i
    
    return letter_order


def interpolate_missing_level(
    missing_level: str,
    known_levels: Dict[str, int],
    level_hierarchy: List[str],
) -> Optional[int]:
    """
    Interpolate the position of a missing level between known levels.
    Handles levels with numeric suffixes (e.g., B80, D35) by matching against base level (B, D).
    Returns the interpolated index or None if interpolation not possible.
    """
    if not missing_level:
        return None
    
    # Check exact match first
    if missing_level in known_levels:
        return known_levels[missing_level]
    
    letter, num = extract_level_parts(missing_level)
    if letter is None:
        return None
    
    # If just the letter exists (without numeric suffix), use its index
    if letter in known_levels:
        return known_levels[letter]
    
    # If numeric suffix exists, try to interpolate within same letter
    if num is not None:
        lower_level = None
        upper_level = None
        lower_index = None
        upper_index = None
        
        for level_str, idx in known_levels.items():
            level_letter, level_num = extract_level_parts(level_str)
            if level_letter == letter:
                if level_num is not None:
                    if level_num < num and (lower_index is None or level_num > (extract_level_parts(lower_level)[1] or 0)):
                        lower_level = level_str
                        lower_index = idx
                    if level_num > num and (upper_index is None or level_num < (extract_level_parts(upper_level)[1] or 0)):
                        upper_level = level_str
                        upper_index = idx
        
        # Linear interpolation between adjacent known levels
        if lower_index is not None and upper_index is not None:
            _, lower_num = extract_level_parts(lower_level)
            _, upper_num = extract_level_parts(upper_level)
            if lower_num is not None and upper_num is not None and lower_num < upper_num:
                ratio = (num - lower_num) / (upper_num - lower_num)
                interpolated = lower_index + ratio * (upper_index - lower_index)
                return interpolated
    
    return None


def classify_grade_level(
    student_level: Optional[str],
    expected_level: Optional[str],
    grade_criteria: Dict[str, Any],
    level_index: Optional[Dict[str, int]] = None,
    subject: Optional[str] = None,
) -> str:
    """
    Classify student's worksheet level vs. expected level.
    1. Try page_index-based comparison (from Excel)
    2. Fall back to hierarchy with interpolation for missing levels
    Returns: 'ABOVE GRADE LEVEL', 'AT GRADE LEVEL', or 'BELOW GRADE LEVEL'.
    """
    if not student_level or not expected_level:
        return ""

    # Try page_index-based comparison first
    if level_index and isinstance(level_index, dict):
        student_idx = level_index.get(student_level)
        expected_idx = level_index.get(expected_level)
        
        # Try interpolation if either is missing
        if student_idx is None and subject:
            subject_levels = grade_criteria.get(f"{subject}_levels", [])
            student_idx = interpolate_missing_level(student_level, level_index, subject_levels)
        if expected_idx is None and subject:
            subject_levels = grade_criteria.get(f"{subject}_levels", [])
            expected_idx = interpolate_missing_level(expected_level, level_index, subject_levels)
        
        # Compare if both have indices
        if student_idx is not None and expected_idx is not None:
            if student_idx > expected_idx:
                return "ABOVE GRADE LEVEL"
            elif student_idx < expected_idx:
                return "BELOW GRADE LEVEL"
            else:
                return "AT GRADE LEVEL"

    # Fallback to letter hierarchy with interpolation
    letter_order = build_letter_order_from_criteria(grade_criteria, subject)
    
    student_idx = letter_order.get(student_level)
    expected_idx = letter_order.get(expected_level)
    
    # Try interpolation if either is missing
    if student_idx is None:
        student_idx = interpolate_missing_level(student_level, letter_order, 
                                                grade_criteria.get(f"{subject}_levels", []))
    if expected_idx is None:
        expected_idx = interpolate_missing_level(expected_level, letter_order,
                                                 grade_criteria.get(f"{subject}_levels", []))
    
    if student_idx is None or expected_idx is None:
        return ""
    
    if student_idx > expected_idx:
        return "ABOVE GRADE LEVEL"
    elif student_idx < expected_idx:
        return "BELOW GRADE LEVEL"
    else:
        return "AT GRADE LEVEL"


def aggregate_secondary(df: pd.DataFrame, key_col: str) -> pd.DataFrame:
    """
    Reduce the secondary dataset to one row per student by aggregating:
    - numeric columns: max
    - non-numeric columns: first
    """
    if df.empty:
        return df
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols]
    agg: Dict[str, Any] = {key_col: "first"}
    for c in numeric_cols:
        if c != key_col:
            agg[c] = "max"
    for c in non_numeric_cols:
        if c != key_col:
            agg[c] = "first"
    grouped = df.groupby(key_col, as_index=False).agg(agg)
    return grouped


def merge_datasets(
    students_df: pd.DataFrame,
    activities_df: Optional[pd.DataFrame],
    key_col: str,
) -> pd.DataFrame:
    if activities_df is not None and not activities_df.empty:
        activities_agged = aggregate_secondary(activities_df, key_col)
        merged = pd.merge(students_df, activities_agged, on=key_col, how="left")
    else:
        merged = students_df.copy()
    return merged


def evaluate_condition(row: pd.Series, cond: Dict[str, Any]) -> bool:
    field = cond.get("field")
    op = cond.get("op")
    value = cond.get("value")
    if field is None or op is None:
        return False
    left = _safe_get(row, field)
    if op == "exists":
        return left is not None
    func = OPERATORS.get(op)
    if func is None:
        return False
    return bool(func(left, value))


def evaluate_awards(row: pd.Series, rules: Dict[str, Any]) -> List[str]:
    awards: List[str] = []
    for award in rules.get("awards", []):
        name = award.get("name")
        conditions = award.get("conditions", [])
        if not name:
            continue
        if all(evaluate_condition(row, cond) for cond in conditions):
            awards.append(name)
    return awards


def process_awards(
    students_csv: str,
    activities_csv: Optional[str],
    rules_json: str,
    grade_criteria_json: Optional[str] = None,
    levels_excel: Optional[str] = None,
) -> pd.DataFrame:
    rules = load_rules(rules_json)
    id_field = rules.get("id_field", "StudentID")
    name_field = rules.get("name_field")

    # Load grade criteria for level classification
    grade_criteria = {}
    if grade_criteria_json:
        grade_criteria = load_grade_criteria(grade_criteria_json)

    # Build page_index mapping from Excel for accurate level comparison
    level_index = build_level_index_mapping(levels_excel)

    # Load the levels lookup table from Excel if provided
    levels_lookup = {}
    if levels_excel:
        try:
            levels_df = pd.read_excel(levels_excel, sheet_name="link_table")
            for _, row in levels_df.iterrows():
                key = (row["grade"], row["subject"], row["month"])
                levels_lookup[key] = row["level"]
        except Exception as e:
            print(f"Warning: Could not load levels Excel: {e}")

    students_df = pd.read_csv(students_csv)
    activities_df = pd.read_csv(activities_csv) if activities_csv else None

    if id_field not in students_df.columns:
        raise ValueError(f"id_field '{id_field}' not found in students CSV")

    merged = merge_datasets(students_df, activities_df, id_field)

    # Compute awards per row
    result_rows: List[Dict[str, Any]] = []
    for _, row in merged.iterrows():
        award_list = evaluate_awards(row, rules)
        out: Dict[str, Any] = {
            id_field: _safe_get(row, id_field),
            "Awards": "; ".join(award_list) if award_list else "",
        }
        if name_field and name_field in merged.columns:
            out[name_field] = _safe_get(row, name_field)

        # Add grade-level classification if we have the necessary fields
        if (
            grade_criteria
            and levels_lookup
            and "Grade" in merged.columns
            and "Subject" in merged.columns
            and "Month" in merged.columns
            and "WorksheetLevel" in merged.columns
        ):
            grade = _safe_get(row, "Grade")
            subject = _safe_get(row, "Subject")
            month = _safe_get(row, "Month")
            student_level = _safe_get(row, "WorksheetLevel")
            expected_level = levels_lookup.get((grade, subject, month))
            
            # Use page_index-based comparison if available
            subject_levels = level_index.get(subject) if level_index else None
            classification = classify_grade_level(
                student_level,
                expected_level,
                grade_criteria,
                level_index=subject_levels,
                subject=subject,
            )
            out["GradeLevel_Classification"] = classification

        result_rows.append(out)

    return pd.DataFrame(result_rows)
