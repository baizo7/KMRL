# processor/ocr.py
import pdfplumber

def pdf_to_text(pdf_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                p = page.extract_text()
                if p:
                    text += p + "\n"
    except Exception as e:
        print("OCR error:", e)
    return text.strip()
