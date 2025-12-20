from pathlib import Path
import win32com.client
import shutil
import tempfile

# Copy DOCX to temp directory to avoid OneDrive locks
source = Path('data/certificates_rerun/Emma Petruk - Award.docx').resolve()
temp_docx = Path(tempfile.gettempdir()) / 'Emma_Award_temp.docx'
shutil.copy(source, temp_docx)

# Convert to PDF - use unique filename to avoid locks
pdf_path = Path('data/diploma/Emma Petruk - Award.pdf').resolve()
pdf_temp = Path(tempfile.gettempdir()) / 'Emma_Award_temp.pdf'
import datetime
pdf_final = pdf_path.parent / f"Emma Petruk - Award_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"

word = win32com.client.Dispatch('Word.Application')
word.Visible = False
doc = word.Documents.Open(str(temp_docx), ReadOnly=False)
doc.ExportAsFixedFormat(
    OutputFileName=str(pdf_temp),
    ExportFormat=17,
    OpenAfterExport=False
)
doc.Close(False)
word.Quit()

# Copy PDF from temp to final location with unique name
shutil.copy(pdf_temp, pdf_final)
print(f'PDF created: {pdf_final}')
