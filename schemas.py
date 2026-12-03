from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

class ExtractedInvoice(BaseModel):
    season: str = Field(
        description="Rok lub sezon operacyjny w formacie RRRR (np. '2026'), odczytany z daty dokumentu."
    )
    type: Literal["expense", "income"] = Field(
        description="Typ operacji: 'expense' dla faktury zakupowej/paragonu (domyślnie), 'income' dla faktury sprzedażowej."
    )
    title: str = Field(
        description="Krótki, konkretny opis zakupu lub nazwa głównej pozycji z dokumentu (np. 'Paliwo ON - Orlen')."
    )
    category_name: str = Field(
        description="Najlepiej dopasowana nazwa kategorii z przekazanej listy dostępnych kategorii."
    )
    quantity: float = Field(
        description="Ilość zasobu lub liczba sztuk (musi być > 0; domyślnie 1.0, jeśli nie podano na dokumencie)."
    )
    unit: str = Field(
        description="Jednostka miary, np. 'szt.', 'l', 'kg', 'godz.', 'usł.' (domyślnie 'szt.')."
    )
    unit_price: float = Field(
        description="Cena jednostkowa jednej jednostki zasobu (nieujemna)."
    )
    total_amount: float = Field(
        description="Łączna kwota do zapłaty z dokumentu (nieujemna)."
    )
    operation_date: str = Field(
        description="Data wystawienia dokumentu w formacie YYYY-MM-DD."
    )

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("Ilość (quantity) musi być większa od zera.")
        return value

    @field_validator("unit_price", "total_amount")
    @classmethod
    def amounts_must_be_non_negative(cls, value: float) -> float:
        if value < 0:
            raise ValueError("Kwota nie może być ujemna.")
        return value

class ExtractionResponse(BaseModel):
    filename: str
    extracted_data: ExtractedInvoice
    saved_to_tracker: bool = False
    tracker_response: Optional[dict] = None