from __future__ import annotations

from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Iterable, Optional

import pandas as pd
from docx import Document
from sys import platform

TEMPLATE_MAP = {
    "Award": "Certificate of Award.docx",
    "Certificate": "Certificate of Recognition.docx",
    "Welcome": "Certificate of Welcome.docx",
}

PLACEHOLDERS = {
    "name": "[[NAME]]",
    "diploma": "[[DIPLOMA]]",
    "date": "[[DATE]]",
    "subjects": "[[SUBJECTS]]",
    "success": "[[SUCCESS]]",
}


def _replace_placeholders(doc: Document, mapping: Dict[str, str]) -> None:
    """Replace placeholders in all paragraphs and table cells."""
    # Paragraphs
    for p in doc.paragraphs:
        for key, value in mapping.items():
            token = PLACEHOLDERS.get(key)
            if token and token in p.text:
                # Replace across runs
                for r in p.runs:
                    r.text = r.text.replace(token, value)
        # Fallback: replace known literal placeholders seen in templates
        lower_text = p.text.lower()
        if "junior pierre" in lower_text and mapping.get("name"):
            for r in p.runs:
                r.text = r.text.replace("JUNIOR PIERRE", mapping["name"])
        if "kumon subject program" in lower_text and mapping.get("success"):
            for r in p.runs:
                r.text = r.text.replace("Kumon subject Program", mapping["success"])
        if "the kumon math level 3a and kumon reading levels 7a & 6a" in lower_text and mapping.get("success"):
            for r in p.runs:
                r.text = r.text.replace("The Kumon Math Level 3A and Kumon Reading Levels 7A & 6A", mapping["success"])
    # Tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for key, value in mapping.items():
                    token = PLACEHOLDERS.get(key)
                    if token and token in cell.text:
                        for p in cell.paragraphs:
                            for r in p.runs:
                                r.text = r.text.replace(token, value)
                    # Fallback replacements in tables too
                    lower_text = cell.text.lower()
                    if "junior pierre" in lower_text and mapping.get("name"):
                        for p in cell.paragraphs:
                            for r in p.runs:
                                r.text = r.text.replace("JUNIOR PIERRE", mapping["name"])
                    if "kumon subject program" in lower_text and mapping.get("success"):
                        for p in cell.paragraphs:
                            for r in p.runs:
                                r.text = r.text.replace("Kumon subject Program", mapping["success"])
                    if "the kumon math level 3a and kumon reading levels 7a & 6a" in lower_text and mapping.get("success"):
                        for p in cell.paragraphs:
                            for r in p.runs:
                                r.text = r.text.replace("The Kumon Math Level 3A and Kumon Reading Levels 7A & 6A", mapping["success"])


def _letter_part(level: Optional[str]) -> str:
    """Extract the base level letter part (e.g., '3A20' -> '3A', 'AI160' -> 'AI')."""
    if not level:
        return ""
    s = str(level).strip()
    # remove spaces and upper
    s = s.replace(' ', '').upper()
    # split letters+digits
    i = 0
    while i < len(s) and (s[i].isalnum() and not s[i].isdigit()):
        i += 1
    # s[:i] may still include trailing letter after digit starts; better regex
    import re
    m = re.match(r'^([A-Z0-9]+?)(\d+)$', s)
    if m:
        return m.group(1)
    return s


def _completed_level(current_level: Optional[str]) -> str:
    """Get the completed level from current level (e.g., 'F70' -> 'E', '3A20' -> '4A')."""
    if not current_level:
        return ""
    base = _letter_part(current_level)
    if not base:
        return ""
    
    # Level progression: 7A, 6A, 5A, 4A, 3A, 2A, A, B, C, D, E, F, G, H, I, J, K, L, M, N, O...
    # For numbered levels (7A-2A), decrement works backward (e.g., 3A -> 4A completed)
    # For letter levels (A-O), go back one letter (e.g., F -> E completed)
    
    import re
    # Check if it's a numbered level like 7A, 6A, etc.
    if re.match(r'^\d+A$', base):
        num = int(base[:-1])
        if num < 7:
            return f"{num + 1}A"
        return base  # 7A has no previous
    
    # Single letter levels A-O
    if len(base) == 1 and base.isalpha():
        if base == 'A':
            return '2A'
        # Go back one letter: B->A, C->B, F->E, etc.
        prev_letter = chr(ord(base) - 1)
        return prev_letter
    
    # Multi-letter or special cases
    return base


def generate_certificates(
    classified_csv: str,
    template_dir: str,
    output_dir: str,
    students_filter: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """
    Generate per-student certificates based on Diploma type using DOCX templates.
    - classified_csv: path to CSV containing 'Full Name', 'Diploma', and optionally 'Subject'
    - template_dir: folder containing templates 'Certificate of Award.docx', 'Certificate of Recognition.docx', 'Certificate of Welcome.docx'
    - output_dir: target folder for generated DOCX certificates

    Templates should include placeholders:
      [[NAME]], [[DIPLOMA]], [[DATE]], [[SUBJECTS]]
    """
    csv_path = Path(classified_csv)
    tmpl_dir = Path(template_dir)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)
    if students_filter:
        names = set(n.strip() for n in students_filter)
        df = df[df['Full Name'].isin(names)]

    # Aggregate subject list per student (for placeholder)
    subjects_map: Dict[str, str] = {}
    for name, group in df.groupby("Full Name"):
        subs = sorted(set(str(s) for s in group["Subject"].dropna()))
        subjects_map[name] = ", ".join(subs)

    outputs = []
    today_str = datetime.now().strftime("%b %d, %Y")
    for name, group in df.groupby("Full Name"):
        diploma = str(group["Diploma"].iloc[0]) if "Diploma" in group.columns and not group.empty else ""
        if not diploma:
            # Skip students without a diploma assignment
            continue
        tmpl_name = TEMPLATE_MAP.get(diploma)
        if not tmpl_name:
            # Unknown diploma type; skip
            continue
        tmpl_path = tmpl_dir / tmpl_name
        doc: Document
        if tmpl_path.exists():
            try:
                # Load template
                doc = Document(str(tmpl_path))
            except Exception:
                # Fallback: create a simple document if template is invalid/corrupted
                doc = Document()
                doc.add_heading('Certificate', level=0)
        else:
            # Fallback: create a simple document if template is missing
            doc = Document()
            doc.add_heading('Certificate', level=0)
        # Build success text
        # Build success details per subject - show completed level for Award/Certificate, current level for Welcome
        math_level = None
        reading_level = None
        math_current = None
        reading_current = None
        for _, r in group.iterrows():
            subj = str(r.get('Subject', '')).strip().lower()
            norm = r.get('NormalizedLevel') or r.get('Highest WS Completed This Month')
            completed = _completed_level(norm)
            current = _letter_part(norm)
            if subj.startswith('math'):
                math_level = completed
                math_current = current
            elif subj.startswith('reading'):
                reading_level = completed
                reading_current = current
        subjects_text = subjects_map.get(name, "")
        # Success text formatting to match template phrasing
        if diploma == 'Welcome':
            # Welcome diplomas show current level in "Kumon Math A and Reading 5A Program" format
            parts = []
            if math_current:
                parts.append(f"Kumon Math {math_current}")
            if reading_current:
                if parts:
                    parts.append(f"and Reading {reading_current}")
                else:
                    parts.append(f"Reading {reading_current}")
            if parts:
                success_text = " ".join(parts) + " Program"
            else:
                success_text = subjects_text
        else:
            parts = []
            if math_level:
                parts.append(f"Kumon Math Level {math_level}")
            if reading_level:
                if parts:
                    parts.append(f"and Kumon Reading Level {reading_level}")
                else:
                    parts.append(f"Kumon Reading Level {reading_level}")
            success_text = " ".join(parts) if parts else subjects_text

        mapping = {
            "name": name,
            "diploma": diploma,
            "date": today_str,
            "subjects": subjects_text,
            "success": success_text,
        }
        try:
            _replace_placeholders(doc, mapping)
        except Exception:
            # If replacement fails, append basic fields
            doc.add_paragraph(f"Name: {name}")
            doc.add_paragraph(f"Diploma: {diploma}")
            doc.add_paragraph(f"Date: {today_str}")
            subs = subjects_map.get(name, "")
            if subs:
                doc.add_paragraph(f"Subjects: {subs}")

        # Save output
        safe_name = name.replace("/", "-").replace("\\", "-")
        out_path = out_dir / f"{safe_name} - {diploma}.docx"
        # Handle locked file by saving to a unique filename if needed
        try:
            doc.save(str(out_path))
        except PermissionError:
            unique = out_dir / f"{safe_name} - {diploma} - {datetime.now().strftime('%Y%m%d%H%M%S')}.docx"
            doc.save(str(unique))
            out_path = unique

        # Post-process with Microsoft Word COM to replace text inside shapes/textboxes (Windows only)
        def _word_replace(docx_path: Path, mapping: Dict[str, str]) -> None:
            try:
                import win32com.client as win32
                word = win32.Dispatch('Word.Application')
                word.Visible = False
                doc = word.Documents.Open(str(docx_path))
                # Replace in main content
                for key, val in mapping.items():
                    token = PLACEHOLDERS.get(key)
                    targets = [token] if token else []
                    # Add literal fallbacks
                    if key == 'name':
                        targets.append('JUNIOR PIERRE')
                    if key == 'success':
                        targets.append('The Kumon Math Level 3A and Kumon Reading Levels 7A & 6A')
                        targets.append('Kumon Math Level 3A and Kumon Reading Levels 6A')
                        targets.append('The Kumon Math Level 3A and Kumon Reading Levels 6A')
                        targets.append('Kumon subject Program')
                    for t in targets:
                        if not t:
                            continue
                        find = doc.Content.Find
                        find.Text = t
                        find.Replacement.Text = val
                        find.Forward = True
                        find.Wrap = 1  # wdFindContinue
                        find.Format = False
                        find.Execute(Replace=2)  # wdReplaceAll
                # Replace inside shapes/text frames
                for shp in doc.Shapes:
                    try:
                        if shp.TextFrame.HasText:
                            rng = shp.TextFrame.TextRange
                            text = rng.Text
                            for key, val in mapping.items():
                                token = PLACEHOLDERS.get(key)
                                if token and token in text:
                                    rng.Text = text.replace(token, val)
                                    text = rng.Text
                                if key == 'name' and 'JUNIOR PIERRE' in text:
                                    rng.Text = text.replace('JUNIOR PIERRE', val)
                                    text = rng.Text
                                if key == 'success':
                                    for literal in ['The Kumon Math Level 3A and Kumon Reading Levels 7A & 6A',
                                                   'Kumon Math Level 3A and Kumon Reading Levels 6A',
                                                   'The Kumon Math Level 3A and Kumon Reading Levels 6A',
                                                   'Kumon subject Program']:
                                        if literal in text:
                                            rng.Text = text.replace(literal, val)
                                            text = rng.Text
                    except Exception:
                        continue
                doc.Save()
                doc.Close(False)
                word.Quit()
            except Exception:
                # Non-critical: skip if COM not available or fails
                pass

        if platform.startswith('win'):
            _word_replace(out_path, mapping)
        outputs.append({"Full Name": name, "Diploma": diploma, "Certificate": str(out_path)})

    return pd.DataFrame(outputs)


if __name__ == "__main__":
    # Default runner to generate certificates & PDFs for selected students
    from docx2pdf import convert
    root = Path(__file__).resolve().parents[2]
    classified = root / "data" / "Student_List_by_Subject_classified_v1.1.0.csv"
    templates = root / "data"
    out_docs = root / "data" / "certificates"
    out_pdfs = root / "data" / "diploma"
    out_pdfs.mkdir(parents=True, exist_ok=True)

    selected = ["Hanelle Donovan", "Carter Moore", "Emma Petruk"]
    df = generate_certificates(str(classified), str(templates), str(out_docs), students_filter=selected)
    print(f"Wrote {len(df)} certificates to {out_docs}")

    # Convert each generated DOCX to PDF in /data/diploma
    for _, row in df.iterrows():
        docx_path = Path(row["Certificate"])
        pdf_path = out_pdfs / (docx_path.stem + ".pdf")
        try:
            convert(str(docx_path), str(pdf_path))
        except Exception as e:
            print(f"Warning: PDF conversion failed for {docx_path}: {e}")
    print(f"PDFs written to {out_pdfs}")
