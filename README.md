# eBOM to mBOM Transformer Middleware

A robust FastAPI-based middleware designed to transform hierarchical Engineering Bills of Materials (eBOMs) into manufacturing-ready, flattened Manufacturing Bills of Materials (mBOMs).

## 🚀 Overview

In product engineering, an **eBOM** is often hierarchical, representing the functional design. However, manufacturing requires an **mBOM**—a flattened list that includes quantities aggregated across the assembly, along with manufacturing-specific items like packaging, lubricants, and waste factors.

This middleware automates that bridge, applying business logic and pushing the results to a (mock) ERP system.

## ✨ Key Features

- **Hierarchical Flattening**: Recursively traverses nested BOM structures to aggregate total quantities.
- **Manufacturing Enrichment Rules**:
    - **Waste Factor**: Automatically adds a 10% buffer to consumables (screws, bolts, nuts, etc.).
    - **Assembly Logic**: Parts prefixed with `ASSY-` automatically trigger the addition of packaging materials and assembly aids (e.g., Loctite).
- **Mock ERP Integration**: Transformed BOMs are persisted to a local JSONL "database" (`data/erp_db.jsonl`).
- **Robust Validation**: Built with Pydantic for strict schema enforcement.
- **Modern Tooling**: Managed with `uv` for lightning-fast dependency resolution.

## 🛠️ Project Structure

```text
.
├── main.py              # FastAPI application and routes
├── transformer.py       # Core transformation and enrichment logic
├── erp_client.py        # Mock ERP storage client
├── schemas.py           # Pydantic data models
├── test_transformation.py # Comprehensive test suite
├── pyproject.toml       # Project metadata and dependencies
└── data/                # Local storage for mock ERP records
```

## 🚦 Getting Started

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed.
- Python 3.12+

### Installation

1. Clone the repository:
   ```bash
   git clone git@github.com:kangkabseok2021/ebom2mbom.git
   cd ebom2mbom
   ```

2. Sync dependencies:
   ```bash
   uv sync
   ```

### Running the API

Start the middleware server:
```bash
uv run python main.py
```
The API will be available at `http://localhost:8000`. You can explore the interactive docs at `http://localhost:8000/docs`.

### Running Tests

Execute the test suite to verify transformation logic:
```bash
uv run pytest
```

## 📖 API Usage

### `POST /transform`

Transforms a nested eBOM into a flat mBOM and saves it to the ERP.

**Example Request Payload:**
```json
{
  "part_number": "ASSY-001",
  "description": "Main Assembly",
  "quantity": 1,
  "unit": "PCS",
  "children": [
    {
      "part_number": "SCR-01",
      "description": "M3 Screw",
      "quantity": 4,
      "unit": "PCS"
    }
  ]
}
```

## 📜 License

MIT
