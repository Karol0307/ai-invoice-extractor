import os
import httpx
from schemas import ExtractedInvoice

def get_tracker_url() -> str:
    return os.getenv("TRACKER_API_URL", "http://localhost:3000").rstrip("/")

async def fetch_categories() -> list[dict]:
    url = f"{get_tracker_url()}/api/categories"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError:
        return []

async def save_operation(invoice: ExtractedInvoice, categories: list[dict]) -> dict:
    if not categories:
        raise ValueError(
            "Nie udało się pobrać kategorii z operational-cost-tracker. Upewnij się, że serwis na porcie 3000 działa."
        )

    category_id = next(
        (
            cat["id"]
            for cat in categories
            if cat["name"].strip().lower() == invoice.category_name.strip().lower()
        ),
        categories[0]["id"],
    )

    payload = {
        "season": invoice.season,
        "type": invoice.type,
        "title": invoice.title,
        "category_id": category_id,
        "quantity": invoice.quantity,
        "unit": invoice.unit,
        "unit_price": invoice.unit_price,
        "total_amount": invoice.total_amount,
        "operation_date": invoice.operation_date,
    }

    url = f"{get_tracker_url()}/api/operations"
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        return response.json()