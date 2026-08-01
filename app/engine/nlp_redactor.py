import cv2
import easyocr
import spacy
from app.config import settings

class TextRedactor:
    def __init__(self):
        # Initialize EasyOCR and spaCy NER pipeline
        self.reader = easyocr.Reader(['en'], gpu=False)
        self.nlp = spacy.load(settings.SPACY_MODEL)

    def extract_and_anonymize(self, image_path: str) -> tuple[str, str]:
        """Extracts text via OCR and anonymizes sensitive PII entities using NLP."""
        # 1. Read the image as Grayscale (1 channel) so EasyOCR doesn't crash on img.shape
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        if img is None:
            return "", ""

        # Pass the grayscale numpy array directly into readtext
        ocr_results = self.reader.readtext(img, detail=0)
        
        # Ensure ocr_results is joined cleanly into a single string
        if isinstance(ocr_results, list):
            raw_text = " ".join([str(text) for text in ocr_results])
        else:
            raw_text = str(ocr_results)

        if not raw_text.strip():
            return "", ""

        # 2. Named Entity Recognition
        doc = self.nlp(raw_text)
        sanitized_text = raw_text

        # Target entities to redact
        target_entities = ["PERSON", "DATE", "GPE", "ORG", "CARDINAL", "MONEY"]

        for ent in doc.ents:
            if ent.label_ in target_entities:
                placeholder = f"[{ent.label_}_REDACTED]"
                sanitized_text = sanitized_text.replace(ent.text, placeholder)

        return str(raw_text), str(sanitized_text)