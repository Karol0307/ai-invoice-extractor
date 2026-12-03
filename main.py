import os
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Query, UploadFile

from gemini_service import extract_invoice_data
from schemas import ExtractionResponse
from tracker_client import fetch_categories, save_operation

load_dotenv()

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/webp",
}

app = FastAPI(
    title="AI Invoice Extractor",
    description="Asynchronous microservice for extracting structured data from invoices and receipts (PDF/images) using Google Gemini API.",
    version="1.0.0",
)

@app.get('/health')
def health_check():
    return {
        "status": "ok",
        "service": "ai-invoice-extractor",
        "model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    }

@app.post("/extract", response_model=ExtractionResponse)
async def extract_invoice(
    file: UploadFile = File(..., description="Invoice or receipt file (PDF, JPG, PNG, WEBP)"),
    auto_save: bool = Query(
        default=False,
        description="If True, persists extracted data directly in operational-cost-tracker",
    ),
    ):
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {file.content_type}. Allowed formats: PDF, JPG, PNG, WEBP.",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    categories = await fetch_categories()
    category_names = [cat["name"] for cat in categories] if categories else None

    try:
        extracted = extract_invoice_data(
            file_bytes=file_bytes,
            mime_type=file.content_type,
            categories=category_names,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to analyze document via Gemini API: {str(exc)}",
        )

    saved = False
    tracker_res = None

    if auto_save:
        try:
            tracker_res = await save_operation(extracted, categories)
            saved = True
        except (ValueError, httpx.HTTPError) as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Data extracted successfully, but failed to save to tracker: {str(exc)}",
            )

    return ExtractionResponse(
        filename=file.filename or "unknown",
        extracted_data=extracted,
        saved_to_tracker=saved,
        tracker_response=tracker_res,
    )
