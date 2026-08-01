from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
import traceback

from app.config import settings
from app.engine.pdf_utils import convert_pdf_to_images, reconstruct_pdf_from_images
from app.engine.cv_redactor import VisualRedactor
from app.engine.nlp_redactor import TextRedactor
from app.services.llm_service import GeminiService

app = FastAPI(title=settings.PROJECT_NAME)

# Initialize Engine Classes
cv_engine = VisualRedactor()
nlp_engine = TextRedactor()

@app.get("/")
def health_check():
    return {"status": "DocuTrust AI Engine Running"}


@app.post("/api/v1/redact-and-query")
async def redact_and_query(
    file: UploadFile = File(...),
    prompt: str = Form("Summarize the key terms of this document.")
):
    try:
        # Save uploaded PDF locally
        temp_pdf_path = os.path.join(settings.TEMP_DIR, file.filename)
        with open(temp_pdf_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 1. Convert PDF to Image pages
        image_paths = convert_pdf_to_images(temp_pdf_path)

        redacted_images = []
        all_sanitized_texts = []

        # 2. Process each page through CV and NLP engines
        for img_path in image_paths:
            print(f"--> Processing image: {img_path}")
            
            # Visual Redaction
            cv_redacted_path = cv_engine.redact_visual_elements(img_path)
            redacted_images.append(cv_redacted_path)

            # Text OCR & Anonymization
            nlp_result = nlp_engine.extract_and_anonymize(cv_redacted_path)
            
            # Debug log to terminal
            print(f"--> Type of nlp_result: {type(nlp_result)}, Content: {nlp_result}")

            # Safely extract text
            if isinstance(nlp_result, (tuple, list)):
                raw_text = nlp_result[0]
                sanitized_page_text = nlp_result[1]
            else:
                sanitized_page_text = str(nlp_result)

            all_sanitized_texts.append(sanitized_page_text)

        # 3. Reconstruct Redacted PDF
        sanitized_pdf_path = os.path.join(settings.TEMP_DIR, "sanitized_" + file.filename)
        reconstruct_pdf_from_images(redacted_images, sanitized_pdf_path)

        full_sanitized_text = "\n\n".join(all_sanitized_texts)

        # 4. Query Gemini with Sanitized Text
        llm_response = "Gemini API Key missing - Skipped LLM Generation."
        if settings.GEMINI_API_KEY:
            llm_client = GeminiService()
            llm_response = llm_client.query_sanitized_text(full_sanitized_text, prompt)

        return JSONResponse(content={
            "filename": file.filename,
            "status": "Success",
            "sanitized_pdf_path": sanitized_pdf_path,
            "sanitized_text": full_sanitized_text,
            "llm_response": llm_response
        })

    except Exception as e:
        # PRINT DETAILED STACK TRACE TO TERMINAL
        print("\n" + "="*50)
        print("CRITICAL ERROR DETECTED IN BACKEND:")
        traceback.print_exc()
        print("="*50 + "\n")
        raise HTTPException(status_code=500, detail=str(e))