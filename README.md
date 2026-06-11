# 🐛 Slingbug URL Shortener

A fast, lightweight URL shortener REST API built with **FastAPI** and **PostgreSQL**.

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Framework    | FastAPI                             |
| Server       | Uvicorn                             |
| ORM          | SQLAlchemy 2.x                      |
| Validation   | Pydantic v2                         |
| Database     | PostgreSQL                          |
| Migrations   | Alembic                             |
| Config       | python-dotenv / pydantic-settings   |

---

## Project Structure

```
slingbug/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, middleware, router registration
│   ├── config.py        # Settings loaded from .env
│   ├── database.py      # SQLAlchemy engine, session, Base
│   ├── models.py        # ORM models
│   ├── schemas.py       # Pydantic schemas
│   └── routers/
│       └── urls.py      # All URL endpoints
├── alembic/             # Alembic migration environment
├── .env                 # Local environment variables (not committed)
├── .env.example         # Template for .env
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL running locally (or a connection URL)

### 1. Clone the repository

```bash
git clone <repo-url>
cd slingbug
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/slingbug
BASE_URL=http://localhost:8000
```

| Variable       | Description                                         |
|----------------|-----------------------------------------------------|
| `DATABASE_URL` | PostgreSQL connection string                        |
| `BASE_URL`     | Base URL used when constructing shortened links     |

### 5. Create the database

In your PostgreSQL client run:

```sql
CREATE DATABASE slingbug;
```

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start the development server

```bash
uvicorn app.main:app --reload
```

The API will be available at **http://localhost:8000**.

Interactive docs: **http://localhost:8000/docs**

---

## API Endpoints

### `POST /shorten`

Shorten a URL. If the original URL was already shortened, the existing short code is returned.

**Request body:**
```json
{
  "original_url": "https://example.com/very/long/path"
}
```

**Response `201 Created`:**
```json
{
  "short_url": "http://localhost:8000/abc123",
  "short_code": "abc123"
}
```

---

### `GET /{short_code}`

Redirect to the original URL and increment the click counter.

| Status | Description                        |
|--------|------------------------------------|
| `307`  | Temporary redirect to original URL |
| `404`  | Short code not found               |

---

### `GET /stats/{short_code}`

Get statistics for a shortened URL.

**Response `200 OK`:**
```json
{
  "original_url": "https://example.com/very/long/path",
  "short_code": "abc123",
  "clicks": 42,
  "created_at": "2024-01-15T10:30:00Z"
}
```

| Status | Description          |
|--------|----------------------|
| `200`  | Stats returned       |
| `404`  | Short code not found |

---

### `GET /urls`

List all shortened URLs with their stats.

**Response `200 OK`:**
```json
[
  {
    "id": 1,
    "original_url": "https://example.com/very/long/path",
    "short_code": "abc123",
    "clicks": 42,
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

---

### `DELETE /{short_code}`

Delete a shortened URL entry.

| Status | Description          |
|--------|----------------------|
| `204`  | Deleted successfully |
| `404`  | Short code not found |

---

## Auto-generated Docs

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
