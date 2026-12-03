"""Convert legacy .doc (Word 97-2003) to .docx via Word COM (Windows, needs MS Word).
Usage: python scripts/docs/doc_to_text.py <in.doc> <out_prefix>   -> <out_prefix>.docx (then use scripts/docs/extract_docx.py)
"""
import sys
from pathlib import Path
import win32com.client

src = str(Path(sys.argv[1]).resolve())
prefix = str(Path(sys.argv[2]).resolve())
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(src, ReadOnly=True, ConfirmConversions=False)
    doc.SaveAs2(prefix + ".docx", FileFormat=16)
    doc.Close(False)
finally:
    word.Quit()
print("ok")
