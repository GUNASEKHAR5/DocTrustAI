import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    PROJECT_NAME: str = "DocuTrust AI"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    SPACY_MODEL: str = "en_core_web_sm"
    YOLO_MODEL_PATH: str = "yolov8n.pt"  # Uses default nano YOLO model (downloads automatically)
    TEMP_DIR: str = "temp_files"

settings = Settings()

# Ensure temporary directory exists
os.makedirs(settings.TEMP_DIR, exist_ok=True)