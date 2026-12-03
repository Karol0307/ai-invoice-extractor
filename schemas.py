from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

class ExtractedInvoice(BaseModel):
    season: str = Field(
        description="Operational year or season in YYYY format (e.g., '2026'), extracted from the document date."
    )
    type: Literal["expense", "income"] = Field(
        description="Operation type: 'expense' for purchase invoices/receipts (default), 'income' for sales invoices."
    )
    title: str = Field(
        description="Short, specific English description of the purchase or main item from the document (e.g., 'Diesel Fuel - Orlen')."
    )
    category_name: str = Field(
        description="Best matching category name from the provided list of available categories."
    )
    quantity: float = Field(
        description="Resource quantity or item count (must be > 0; defaults to 1.0 if not specified on the document)."
    )
    unit: str = Field(
        description="Unit of measurement in English, e.g., 'pcs', 'l', 'kg', 'hrs', 'svc' (defaults to 'pcs')."
    )
    unit_price: float = Field(
        description="Unit price per single resource unit (non-negative)."
    )
    total_amount: float = Field(
        description="Total payable amount from the document (non-negative)."
    )
    operation_date: str = Field(
        description="Document issue date in YYYY-MM-DD format."
    )

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("Quantity must be greater than zero.")
        return value

    @field_validator("unit_price", "total_amount")
    @classmethod
    def amounts_must_be_non_negative(cls, value: float) -> float:
        if value < 0:
            raise ValueError("Amount cannot be negative.")
        return value

class ExtractionResponse(BaseModel):
    filename: str
    extracted_data: ExtractedInvoice
    saved_to_tracker: bool = False
    tracker_response: Optional[dict] = None