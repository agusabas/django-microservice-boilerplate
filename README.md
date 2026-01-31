# Django Microservice Boilerplate

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/django-5.1-green.svg)](https://djangoproject.com)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A production-ready Django microservice boilerplate following **Clean Architecture** with DRF, Celery async tasks, and comprehensive observability.

## Architecture

```
Views (HTTP) → Use Cases (Orchestration) → Services (Business Logic) → Models (Domain)
```

Each layer has a single responsibility:
- **Views**: Parse HTTP requests, validate input, return responses
- **Use Cases**: Orchestrate business flows with Input/Output DTOs
- **Services**: Static queries, instance mutations, tuple validations
- **Models**: Domain entities with read-only properties

## Project Structure

```
├── apps/                        # Django applications
│   ├── example/                 # Example app (full Clean Architecture)
│   │   ├── models.py            # Domain entities (BaseModel, TextChoices, properties)
│   │   ├── services/            # Business logic (queries, mutations, validations)
│   │   ├── use_cases/           # Application layer (DTOs, orchestration)
│   │   ├── serializers.py       # Separate Read/Write serializers
│   │   ├── views.py             # Thin HTTP handlers
│   │   ├── filters.py           # django-filter FilterSets
│   │   ├── admin.py             # Django Admin config
│   │   ├── tasks.py             # Celery tasks
│   │   ├── signals.py           # Cross-cutting concerns
│   │   └── tests/               # Tests per layer
│   └── health/                  # Health check endpoints
├── core/                        # Shared utilities
│   ├── models.py                # BaseModel, SoftDeleteModel
│   ├── services.py              # BaseQueryService
│   ├── use_cases.py             # BaseOutput, UseCase protocol
│   ├── permissions.py           # IsOwnerOrAdmin, HasRole
│   ├── pagination.py            # StandardPagination
│   ├── exceptions.py            # Custom exception handler
│   ├── middleware.py             # Request logging
│   ├── celery.py                # Celery app config
│   └── auth.py                  # Service-to-service auth
├── config/
│   └── settings/                # Environment-specific settings
│       ├── base.py              # Shared settings
│       ├── local.py             # Development
│       ├── production.py        # Production (security-hardened)
│       ├── qa.py                # QA
│       └── test.py              # Testing (fast, isolated)
├── docker/                      # Multi-stage Dockerfiles
├── .envs/                       # Environment variable templates
├── gunicorn.conf.py             # Gunicorn production config
├── ruff.toml                    # Ruff linting/formatting
├── pyproject.toml               # pytest, coverage config
└── requirements.txt             # Dependencies
```

## Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose
- Redis & PostgreSQL

### Installation

```bash
git clone https://github.com/agusabas/django-microservice-boilerplate.git
cd django-microservice-boilerplate

# Set up environment
cp .envs/.env.local.example .envs/.env.local

# Start with Docker
docker compose -f local.yaml up --build
```

The service will be available at `http://localhost:8000`

### Endpoints

- `GET /health/` — Basic health
- `GET /health/detailed/` — Health with DB/cache checks
- `GET /api/example/items/` — List items (paginated, filterable)
- `POST /api/example/items/` — Create item
- `GET /api/example/items/<uuid>/` — Item detail
- `PATCH /api/example/items/<uuid>/` — Update item
- `GET /admin/` — Django Admin
- `GET /prometheus/` — Metrics

## Key Patterns

### Service Layer

```python
class ItemService:
    # Queries: Static methods (read-only, optimized)
    @staticmethod
    def get_by_id(item_id: UUID) -> Item | None:
        return Item.objects.select_related("owner").filter(id=item_id).first()

    # Mutations: Instance methods (state changes)
    def activate(self, item: Item) -> Item:
        item.status = Item.Status.ACTIVE
        item.save(update_fields=["status", "updated_at"])
        return item

    # Validations: Return tuple[bool, str]
    def validate_can_activate(self, item: Item) -> tuple[bool, str]:
        if item.status == Item.Status.ARCHIVED:
            return False, "Archived items cannot be activated"
        return True, ""
```

### Use Cases with DTOs

```python
@dataclass(frozen=True, slots=True)
class CreateItemInput:
    title: str
    price: Decimal = Decimal("0.00")

@dataclass(frozen=True, slots=True)
class CreateItemOutput:
    success: bool
    item_id: UUID | None = None
    error: str | None = None

class CreateItemUseCase:
    def execute(self, input_dto: CreateItemInput) -> CreateItemOutput:
        ...
```

### Celery Tasks

```python
@shared_task(bind=True, max_retries=3, autoretry_for=(ConnectionError,), retry_backoff=60)
def process_item_async(self, item_id: str) -> dict:
    # Pass IDs not objects, idempotent, with backoff
    ...
```

## Adding a New App

1. Create the app structure:
   ```
   apps/your_app/
   ├── models.py, services/, use_cases/, serializers.py, views.py, urls.py
   ```

2. Register in `config/settings/base.py`:
   ```python
   PROJECT_APPS = [..., "apps.your_app"]
   ```

3. Add URLs in `core/urls.py`:
   ```python
   path("api/your-app/", include("apps.your_app.urls")),
   ```

## Running Tests

```bash
pytest                              # All tests
pytest --cov=apps --cov-report=html # With coverage
pytest apps/example/tests/          # Specific app
```

## Code Quality

```bash
ruff check .           # Lint
ruff check --fix .     # Auto-fix
ruff format .          # Format
```

## Deployment

```bash
# Production
docker compose -f production.yaml up --build

# QA
docker compose -f qa.yaml up --build
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Framework | Django 5.1 + DRF |
| Database | PostgreSQL 16 |
| Cache/Broker | Redis 7 |
| Async Tasks | Celery 5.4 |
| Scheduler | django-celery-beat |
| Auth | JWT (simplejwt) |
| Server | Gunicorn |
| Static | WhiteNoise |
| Filtering | django-filter |
| Monitoring | Prometheus |
| Linting | Ruff |
| Testing | pytest + factory_boy |

## License

MIT License — see [LICENSE](LICENSE)
