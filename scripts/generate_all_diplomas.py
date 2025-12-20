from pathlib import Path
import sys
sys.path.insert(0, str(Path('.').resolve() / 'src'))
from award_ceremony.certificates import generate_certificates
from docx2pdf import convert

root = Path('.').resolve()
classified = root / 'data' / 'Student_List_by_Subject_classified_v1.1.0.csv'
templates = root / 'data'
out_docs = root / 'data' / 'certificates'
out_pdfs = root / 'data' / 'diploma'
out_pdfs.mkdir(parents=True, exist_ok=True)

# Generate all certificates
print("Generating certificates for all students...")
df = generate_certificates(str(classified), str(templates), str(out_docs))
print(f'Generated {len(df)} certificates in {out_docs}')

# Convert each to PDF
print("\nConverting to PDF...")
success_count = 0
failed = []
for idx, row in df.iterrows():
    docx_path = Path(row['Certificate'])
    pdf_path = out_pdfs / (docx_path.stem + '.pdf')
    try:
        convert(str(docx_path), str(pdf_path))
        success_count += 1
        print(f"  [{success_count}/{len(df)}] {row['Full Name']}")
    except Exception as e:
        failed.append(row['Full Name'])
        print(f"  [FAILED] {row['Full Name']}: {e}")

print(f"\n✓ Successfully generated {success_count} PDFs")
if failed:
    print(f"✗ Failed: {len(failed)} - {', '.join(failed)}")
print(f"\nPDFs saved to {out_pdfs}")
