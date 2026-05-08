# Read-Text API — Clean Architecture with FastAPI

A production-ready Python REST API scaffold following **Clean Architecture** (Ports & Adapters) principles.

## Stack

| Layer | Technology |
|---|---|
| Web Framework | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.x (async) |
| Database | PostgreSQL 16 |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Containerization | Docker + Docker Compose |
| API Docs | OpenAPI (Swagger UI + ReDoc) |

---

## Architecture

```
src/app/
├── core/                    # Enterprise layer — pure domain, zero deps
│   ├── entities/item.py     # Domain entity (dataclass)
│   └── ports/               # Abstract repository interfaces
│
├── use_cases/               # Application layer — orchestrates domain logic
│   └── item_use_cases.py
│
├── adapters/                # Interface adapters
│   ├── api/v1/              # FastAPI routers + Pydantic schemas
│   └── repositories/        # SQLAlchemy implementations
│
└── infrastructure/          # Frameworks & Drivers
    ├── config/settings.py   # pydantic-settings
    └── database/            # Engine, session factory, ORM models
```

**Dependency rule**: inner layers never import outer layers.

---

## Getting Started

### With Docker Compose (recommended)

```bash
# Copy environment file
cp .env.example .env

# Start API + PostgreSQL
docker compose up --build

# Run Alembic migrations (first time)
docker compose --profile migration run --rm migrate
```

- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

### With pgAdmin

```bash
docker compose --profile tools up
```
- **pgAdmin**: http://localhost:5050 (admin@admin.com / admin)

---

## Local Development (without Docker)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env to point POSTGRES_HOST=localhost

# Run migrations
alembic upgrade head

# Start server (hot-reload)
uvicorn app.main:app --reload --app-dir src
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/items` | List items (paginated) |
| `POST` | `/api/v1/items` | Create item |
| `GET` | `/api/v1/items/{id}` | Get item by ID |
| `PATCH` | `/api/v1/items/{id}` | Update item |
| `DELETE` | `/api/v1/items/{id}` | Delete item |
| `GET` | `/health` | Health check |

---

## Database Migrations

```bash
# Auto-generate a new migration
alembic revision --autogenerate -m "add users table"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

## Running Tests

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## PyCharm Setup

1. Open the project root in PyCharm
2. **File → Settings → Project → Python Interpreter** → Add Interpreter → Virtual Environment → select `.venv/`
3. Mark `src/` as **Sources Root** (right-click → Mark Directory As → Sources Root)
4. Set **Working Directory** to project root in your Run Configurations
5. The `PYTHONPATH` env var is set to `src/` automatically in Docker
