from pathlib import Path
import sys
sys.path.insert(0, str(Path('.').resolve()/'src'))
from award_ceremony.certificates import generate_certificates
import win32com.client as win32

root = Path('.').resolve()
classified = root/'data'/'Student_List_by_Subject_classified_v1.1.0.csv'
templates = root/'data'
out_docs = root/'data'/'certificates_rerun'
out_pdfs = root/'data'/'diploma'
out_pdfs.mkdir(parents=True, exist_ok=True)

selected = ["Carter Moore"]
df = generate_certificates(str(classified), str(templates), str(out_docs), students_filter=selected)
print('Wrote', len(df), 'certificates to', out_docs)
for _, row in df.iterrows():
    docx_path = Path(row['Certificate'])
    # Normalize output PDF name to standard folder
    pdf_path = out_pdfs / (docx_path.stem + '.pdf')
    try:
        word = win32.Dispatch('Word.Application')
        word.Visible = False
        doc = word.Documents.Open(str(docx_path))
        # Prefer SaveAs2 with FileFormat=17 (PDF)
        try:
            doc.SaveAs2(str(pdf_path), FileFormat=17)
        except Exception:
            # Fallback to ExportAsFixedFormat with explicit parameters
            doc.ExportAsFixedFormat(
                OutputFileName=str(pdf_path),
                ExportFormat=17,  # wdExportFormatPDF
                OpenAfterExport=False,
                OptimizeFor=0,    # wdExportOptimizeForPrint
                Range=0,          # wdExportAllDocument
                From=1,
                To=1,
                Item=0,           # wdExportDocumentContent
                IncludeDocProps=True,
                KeepIRM=True,
                CreateBookmarks=1, # wdExportCreateHeadingBookmarks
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
