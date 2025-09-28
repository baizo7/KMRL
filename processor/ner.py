# processor/ner.py
import re
import spacy

# English spaCy model (download with: python -m spacy download en_core_web_sm)
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

def extract_entities(text: str):
    dates = re.findall(r'\b\d{1,2}[-/]\d{1,2}[-/]\d{4}\b', text)
    amounts = re.findall(r'(?:₹|INR)\s?[0-9,]+(?:\.\d+)?', text)
    invoices = re.findall(r'(?:Invoice|Inv|Bill)\s*[:#]?\s*([A-Z0-9\-/]+)', text, flags=re.I)
    # SpaCy for extra entities like ORG, DATE, MONEY
    if nlp:
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == "DATE" and ent.text not in dates:
                dates.append(ent.text)
            if ent.label_ == "MONEY" and ent.text not in amounts:
                amounts.append(ent.text)
    return {"dates": list(set(dates)), "amounts": list(set(amounts)), "invoices": list(set(invoices))}
