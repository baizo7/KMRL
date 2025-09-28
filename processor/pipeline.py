# processor/pipeline.py
from .ocr import pdf_to_text
from .classifier import predict_category
from .summarizer import summarize_text
from .ner import extract_entities

def process_document(file_path: str):
    text = pdf_to_text(file_path) or ""
    # classify
    category, confidence = predict_category(text)
    # summarize
    summary = summarize_text(text, sentences_count=2)
    # extract entities
    ents = extract_entities(text)
    return {
        "text": text,
        "category": category,
        "confidence": confidence,
        "summary": summary,
        "dates": ents.get("dates", []),
        "amounts": ents.get("amounts", []),
        "invoices": ents.get("invoices", [])
    }
