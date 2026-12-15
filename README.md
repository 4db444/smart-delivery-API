# Smart Delivery Management System (SDMS)

REST API for **SmartLogi**, a parcel delivery company operating across Morocco. SDMS replaces Excel files and paper registers with a centralized platform to register parcels, assign them to couriers by delivery zone, and track every parcel from creation to final delivery.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Database Migrations](#database-migrations)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Parcel Lifecycle](#parcel-lifecycle)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [Git Workflow](#git-workflow)
- [Project Management](#project-management)

## Features

| User | Capabilities |
|---|---|
| **Sender** | Create delivery requests, list own parcels (in progress and delivered), ask the support chatbot |
| **Recipient** | Track a parcel by its identifier, ask the support chatbot |
| **Courier** | View assigned parcels with priority and zone, update parcel status |
| **Logistics manager** | View all requests, assign parcels to couriers, correct or delete erroneous data, filter / paginate / search, consult the full history of a parcel |

Cross-cutting capabilities:

- Automatic delivery history: every parcel creation and every status change adds a history row
- Filtering, sorting and pagination on all important lists
- Keyword search on parcels, senders and couriers
- Customer support chatbot backed by an already-deployed model (consumed through its REST API)
- Centralized error handling with consistent error responses
- Structured logging of key actions (creation, assignment, status change)

## Tech Stack

- **Python 3.12+**, managed with [uv](https://docs.astral.sh/uv/)
- **FastAPI** for the REST API
- **Pydantic 2** for validation and serialization
- **SQLAlchemy 2** as ORM
- **PostgreSQL** as database
- **Alembic** for migrations
- **pydantic-settings** for configuration from `.env`
- **httpx** for the chatbot HTTP client
- **pytest**, **ruff**, **mypy** for tests and code quality

## Architecture

Modular monolith, organized **by feature**, with a lightweight Clean Architecture inside each module:

```
Router  →  Service  →  Repository  →  Database
```

| Layer | Responsibility | Must NOT contain |
|---|---|---|
| **Router** | HTTP concerns: routes, status codes, dependencies | Business logic |
| **Service** | Business rules, orchestration, logging | SQL / direct DB access |
| **Repository** | Data access (queries, persistence) | Business rules |
| **Mapper** | Explicit conversion SQLAlchemy model → Pydantic schema | Business logic |

Each module is autonomous and owns its router, schemas, models, repository, service and mapper. A module calls another module only through that module's service.

## Project Structure

```
smart-delivery-platform/
├── alembic/                  # Database migrations
├── src/
│   └── sdms/
│       ├── main.py           # App factory, routers, exception handlers
│       ├── core/             # Config, database, logging, exceptions, pagination, enums
│       └── modules/
│           ├── zones/
│           ├── couriers/
│           ├── senders/
│           ├── recipients/
│           ├── parcels/
│           ├── delivery_history/
│           └── chatbot/
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── alembic.ini
├── pyproject.toml
└── README.md
```

Each business module follows the same layout:

```
<module>/
├── router.py
├── schemas.py
├── models.py
├── repository.py
├── service.py
├── mapper.py
└── dependencies.py
```

## Getting Started

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- PostgreSQL 15+ (local install or Docker)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-org>/smart-delivery-platform.git
cd smart-delivery-platform

# 2. Install dependencies (creates the virtual environment automatically)
uv sync

# 3. Create your environment file
cp .env.example .env
# then edit .env with your own values
```

### Start PostgreSQL with Docker (optional)

```bash
docker run --name sdms-db \
  -e POSTGRES_USER=sdms \
  -e POSTGRES_PASSWORD=change_me \
  -e POSTGRES_DB=sdms \
  -p 5432:5432 -d postgres:16
```

## Configuration

All configuration is read from the `.env` file through `pydantic-settings`. **Never commit `.env`**; only `.env.example` is versioned.

| Variable | Description | Example |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+psycopg://sdms:change_me@localhost:5432/sdms` |
| `LOG_LEVEL` | Python logging level | `INFO` |
| `CHATBOT_API_URL` | Base URL of the deployed chatbot model | `https://model.example.com/v1` |
| `CHATBOT_API_KEY` | API key for the chatbot model | `your-key-here` |
| `CHATBOT_TIMEOUT_SECONDS` | HTTP timeout for chatbot calls | `30` |

## Database Migrations

```bash
# Apply all migrations
uv run alembic upgrade head

# Generate a new migration after changing models
uv run alembic revision --autogenerate -m "describe the change"

# Roll back the last migration
uv run alembic downgrade -1
```

## Running the Application

```bash
# Development (auto-reload)
uv run fastapi dev src/sdms/main.py

# Production-like
uv run fastapi run src/sdms/main.py
```

The API is available at `http://localhost:8000`.

## API Documentation

Documentation is generated automatically by FastAPI (OpenAPI):

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`

### Error format

All errors share the same structure:

```json
{
  "code": "PARCEL_NOT_FOUND",
  "message": "Parcel with id 42 was not found."
}
```

| HTTP code | Meaning |
|---|---|
| 404 | Resource not found |
| 409 | Conflict (duplicate, forbidden deletion, invalid status transition) |
| 422 | Validation error |
| 503 | External service (chatbot model) unavailable |

## Parcel Lifecycle

```
created → collected → in stock → in transit → delivered
```

Stored values follow the business vocabulary of the brief: `créé`, `collecté`, `en stock`, `en transit`, `livré`. Priorities: `basse`, `normale`, `haute`.

**Business rule:** every parcel creation and every status change automatically adds a row to the delivery history (status, date, comment), in the same transaction as the change.

## Testing

```bash
# Run all tests
uv run pytest

# With coverage
uv run pytest --cov=src/sdms --cov-report=term-missing
```

- `tests/unit/`: business rules (status transitions, zone-based assignment, automatic history), chatbot client with mocked HTTP
- `tests/integration/`: API endpoints against a test database

## Code Quality

```bash
uv run ruff check .       # lint
uv run ruff format .      # format
uv run mypy src           # type check
```

Conventions: PEP 8, fully typed functions, explicit names, no secrets in the repository.

## Git Workflow

- `main`: stable, always runnable
- `develop`: integration branch
- `feature/SDP-<n>-short-description`: one branch per Jira issue

Commit messages reference the Jira key, for example: `SDP-17: add parcel creation endpoint`.

## Project Management

Planning and tracking are done in Jira, project **smart-delivery-platform** (key `SDP`).

## License

Internal project, all rights reserved. Update this section if a license is chosen.
