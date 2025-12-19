from pathlib import Path
import sys
import win32com.client as win32

sys.path.insert(0, str(Path('.').resolve() / 'src'))
from award_ceremony.certificates import generate_certificates

root = Path('.').resolve()
classified = root / 'data' / 'Student_List_by_Subject_classified_v1.1.0.csv'
templates = root / 'data'
out_docs = root / 'data' / 'certificates_rerun'
out_pdfs = root / 'data' / 'diploma'
out_pdfs.mkdir(parents=True, exist_ok=True)

selected = [
    'Hanelle Donovan',
    'Emma Petruk',
]

df = generate_certificates(str(classified), str(templates), str(out_docs), students_filter=selected)
print('Wrote', len(df), 'certificates to', out_docs)

for _, row in df.iterrows():
    docx_path = Path(row['Certificate'])
    pdf_path = out_pdfs / (docx_path.stem + '.pdf')
    try:
        word = win32.gencache.EnsureDispatch('Word.Application')
        word.DisplayAlerts = 0
        try:
            word.Visible = False
        except Exception:
            pass
        doc = word.Documents.Open(str(docx_path), ReadOnly=True)
        try:
            doc.SaveAs2(str(pdf_path), FileFormat=17)
        except Exception:
            doc.ExportAsFixedFormat(
                OutputFileName=str(pdf_path),
                ExportFormat=17,
                OpenAfterExport=False,
                OptimizeFor=0,
                Range=0,
                From=1,
                To=1,
                Item=0,
                IncludeDocProps=True,
                KeepIRM=True,
                CreateBookmarks=1,
                DocStructureTags=True,
                BitmapMissingFonts=True,
                UseISO19005_1=False,
            )
        finally:
            doc.Close(False)
            word.Quit()
    except Exception as e:
        print('PDF conversion failed for', docx_path, e)

print('PDFs written to', out_pdfs)
