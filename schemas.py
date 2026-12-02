from typing import Literal, Optional
from pydantic import BaseModel, Field

class ExtractedInvoice(BaseModel):
    season: str = Field(
        description="Rok lub sezon operacyjny w formacie RRRR (np. '2026'), odczytany z daty dokumentu."
    )
    type: Literal["expense", "income"] = Field(
        default="expense",
        description="Typ operacji: 'expense' dla faktury zakupowej/paragonu, 'income' dla faktury sprzedażowej."
    )
    title: str = Field(
        description="Krótki, konkretny opis zakupu lub nazwa głównej pozycji z dokumentu (np. 'Paliwo ON - Orlen')."
    )
    category_name: str = Field(
        description="Najlepiej dopasowana nazwa kategorii z przekazanej listy dostępnych kategorii."
    )
    quantity: float = Field(
        gt=0,
        description="Ilość zasobu lub liczba sztuk (domyślnie 1.0, jeśli nie podano na dokumencie)."
    )
    unit: str = Field(
        default="szt.",
        description="Jednostka miary (np. 'szt.', 'l', 'kg', 'godz.', 'usł.')."
    )
    unit_price: float = Field(
        ge=0,
        description="Cena jednostkowa jednej jednostki zasobu."
    )
    total_amount: float = Field(
        ge=0,
        description="Łączna kwota do zapłaty z dokumentu."
    )
    operation_date: str = Field(
        description="Data wystawienia dokumentu w formacie YYYY-MM-DD."
    )

class ExtractionResponse(BaseModel):
    filename: str
    extracted_data: ExtractedInvoice
    saved_to_tracker: bool = False
    tracker_response: Optional[dict] = None