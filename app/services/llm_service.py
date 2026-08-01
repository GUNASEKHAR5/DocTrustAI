from google import genai
from app.config import settings

class GeminiService:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is missing.")
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def query_sanitized_text(self, sanitized_text: str, user_prompt: str) -> str:
        """Sends sanitized text and user question to Gemini API."""
        prompt = f"""
        You are reviewing a sanitized, privacy-protected document. 
        All personal information has been redacted for compliance.
        
        DOCUMENT TEXT:
        {sanitized_text}
        
        USER QUESTION:
        {user_prompt}
        """
        # Updated to the current supported model
        response = self.client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )
        return response.text