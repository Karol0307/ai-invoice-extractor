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
        "Surowce i materiały",
        "Paliwo i eksploatacja",
        "Usługi zewnętrzne",
        "Sprzęt i serwis",
    ]
    categories_text = ", ".join(available_categories)

    prompt = (
        "Przeanalizuj załączony dokument (fakturę lub paragon) i wyciągnij z niego dane operacyjne. "
        f"Dopasuj pole 'category_name' wyłącznie do jednej z dostępnych kategorii: [{categories_text}]. "
        "Jeśli na dokumencie jest wiele pozycji, podsumuj je jako jedną główną operację lub wskaż najważniejszą pozycję."
    )

    document_part = types.Part.from_bytes(
        data=file_bytes,
        mime_type=mime_type,
    )

    response = client.models.generate_content(
        model-model_name,
        contents=[document_part, prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractedInvoice,
            temperature=0.1,
        ),
    )

    return ExtractedInvoice.model_validate_json(response.text)