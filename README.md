# AI Invoice Extractor

Asynchronous Python microservice built with **FastAPI** and **Google Gemini API** that extracts structured financial data from invoices and receipts (PDFs and images) using enforced **Pydantic** schemas and integrates directly with [operational-cost-tracker](https://github.com/Karol0307/operational-cost-tracker).

## Architecture & Data Flow

```text
[Client / Swagger UI]
         │
         ▼  POST /extract (multipart/form-data: PDF/PNG/JPG + ?auto_save=true)
[FastAPI REST API] ──► File MIME & Empty Payload Validation (400 Bad Request)
         │
         ├──► GET /api/categories ──► [Operational Cost Tracker (Node.js / MySQL)]
         │    (dynamic category sync with local fallback)
         ▼
[Google Gemini Multimodal API] ──► Structured Output (enforced Pydantic schema)
         │
         ▼  Field Validators (quantity > 0, non-negative amounts)
[Validated JSON Response]
         │
         ▼  (Optional: if auto_save=true)
[POST /api/operations] ──► Persists record directly in MySQL database
```

## Tech Stack

* **Language & Framework:** Python 3.11+, FastAPI, Uvicorn (ASGI)
* **Data Validation & AI Schema:** Pydantic v2 (`BaseModel`, `Literal`, `@field_validator`)
* **AI Integration:** Google GenAI SDK (`gemini-3.5-flash-lite` multimodal document analysis)
* **Service-to-Service Communication:** `httpx` (`AsyncClient` with timeout & graceful degradation)
* **Configuration & Version Control:** `python-dotenv`, Git

## Project Structure

```text
ai-invoice-extractor/
├── main.py               # FastAPI application, file validation, and REST endpoints
├── gemini_service.py     # Multimodal Gemini API client and Structured Output extraction
├── tracker_client.py     # Async HTTP client syncing categories & saving operations
├── schemas.py            # Pydantic data models and custom field validators
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variables template
└── README.md
```

## Getting Started

### 1. Clone the repository and create a virtual environment

```bash
git clone [https://github.com/Karol0307/ai-invoice-extractor.git](https://github.com/Karol0307/ai-invoice-extractor.git)
cd ai-invoice-extractor
python -m venv venv
```

Activate the virtual environment:
* **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
* **Linux / macOS:** `source venv/bin/activate`

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and provide your Google AI Studio API key:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
TRACKER_API_URL=http://localhost:3000
```

### 4. Run the server

```bash
uvicorn main:app --reload
```

Interactive API documentation (Swagger UI) is available at **`http://localhost:8000/docs`**.

## API Endpoints

### `GET /health`
Returns service status and active Gemini model configuration.

### `POST /extract`
Accepts a document file (`application/pdf`, `image/jpeg`, `image/png`, `image/webp`) via `multipart/form-data`, extracts structured operational fields, and optionally persists the entry in `operational-cost-tracker`.

* **Query Parameters:**
  * `auto_save` (`bool`, default: `false`) — when `true`, maps `category_name` to `category_id` and forwards the record to `POST /api/operations`.
* **Response (`200 OK` with `auto_save=true`):**

```json
{
  "filename": "invoice_keychron.png",
  "extracted_data": {
    "season": "2025",
    "type": "expense",
    "title": "Klawiatura bezprzewodowa Keychron K1X Low Profile Red Switch White Backlight TKL 80%",
    "category_name": "Equipment & Repairs",
    "quantity": 1,
    "unit": "szt.",
    "unit_price": 279,
    "total_amount": 279,
    "operation_date": "2025-02-11"
  },
  "saved_to_tracker": true,
  "tracker_response": {
    "id": 8,
    "season": "2025",
    "type": "expense",
    "title": "Klawiatura bezprzewodowa Keychron K1X Low Profile Red Switch White Backlight TKL 80%",
    "category_id": 4,
    "category_name": "Equipment & Repairs",
    "quantity": "1.00",
    "unit": "szt.",
    "unit_price": "279.00",
    "total_amount": "279.00",
    "operation_date": "2025-02-11"
  }
}
```

* **Error Responses:**
  * `400 Bad Request` — unsupported MIME type or empty file upload.
  * `502 Bad Gateway` — upstream failure in Gemini API or unreachable `operational-cost-tracker` service when `auto_save=true`.