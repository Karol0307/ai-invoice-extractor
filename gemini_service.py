import os
from google import genai
from google.genai import types
from schemas import ExtractedInvoice


def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Missing GEMINI API KEY in environment variables.")
    return genai.Client(api_key=api_key)


def extract_invoice_data(
    file_bytes: bytes,
    mime_type: str,
    categories: list[str] | None = None,
) -> ExtractedInvoice:
    client = get_gemini_client()
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    available_categories = categories or [
        "Materials & Supplies",
        "Fuel & Operations",
        "External Services",
        "Equipment & Repairs",
    ]
    categories_text = ", ".join(available_categories)

    prompt = (
        "Analyze the attached financial document (invoice or receipt) and extract structured operational data. "
        f"Match the 'category_name' field strictly to one of the available categories: [{categories_text}]. "
        "Provide the 'title' and 'unit' (e.g., 'pcs', 'l', 'kg', 'hrs') in English, translating them if the source document is in another language. "
        "If the document contains multiple line items, summarize them as a single primary operation or extract the main item."
    )

    document_part = types.Part.from_bytes(
        data=file_bytes,
        mime_type=mime_type,
    )

    response = client.models.generate_content(
        model=model_name,
        contents=[document_part, prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractedInvoice,
            temperature=0.1,
        ),
    )

    return ExtractedInvoice.model_validate_json(response.text)