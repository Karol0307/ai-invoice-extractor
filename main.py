import os
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

app = FastAPI(
    title="AI Invoice Extractor",
    description="Mikroserwis do ekstrakcji danych z faktur i paragonów (PDF/obrazy) przy użyciu Google Gemini API.",
    version="1.0.0",
)

@app.get('/health')
def health_check():
    return {
        "status": "ok",
        "service": "ai-invoice-extractor",
        "model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    }