import argparse
from pathlib import Path

from award_ceremony.rules_engine import process_awards


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Determine awards for students from CSVs")
    p.add_argument("--students", required=True, help="Path to students CSV")
    p.add_argument("--activities", required=False, default=None, help="Path to activities CSV (optional)")
    p.add_argument("--rules", required=False, default=str(Path("rules") / "rules_sample.json"), help="Path to award rules JSON")
    p.add_argument("--grade-criteria", required=False, default=None, help="Path to grade level criteria JSON (optional)")
    p.add_argument("--levels-excel", required=False, default=None, help="Path to Levels_By_grade.xlsx for worksheet-to-grade mapping (optional)")
    p.add_argument("--output", required=False, default=str(Path("data") / "awards_output.csv"), help="Path to write awards CSV")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    df = process_awards(
        args.students,
        args.activities,
        args.rules,
        grade_criteria_json=args.grade_criteria,
        levels_excel=args.levels_excel,
    )
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")


if __name__ == "__main__":
    main()
