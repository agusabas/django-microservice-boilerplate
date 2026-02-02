# Upgrade Plan — Django Microservice Boilerplate

## PHASE 0: Analyze ✅
- [x] Read boilerplate completely
- [x] Read all skill references (23 reference files across 3 skills)
- [x] Create this upgrade plan

## PHASE 1: django-clean-drf (Structure & Architecture) ✅
- [x] 1.1 Restructure folders — Added `core/` base classes (models, services, use_cases, permissions, pagination, exceptions, middleware)
- [x] 1.2 Domain models — Created `BaseModel` (UUID PK, timestamps), `SoftDeleteModel`, example `Item` model with TextChoices, properties, indexes
- [x] 1.3 Service layer — Created `ItemService` with static queries, instance mutations, tuple validations
- [x] 1.4 Use case layer — Created DTOs with `@dataclass(frozen=True, slots=True)`, use cases for CRUD operations
- [x] 1.5 Views & serializers — Separate Read/Write serializers, thin views delegating to use cases
- [x] 1.6 Pagination, filtering, search, ordering — `StandardPagination`, `ItemFilter` with django-filter, search/ordering support
- [x] 1.7 JWT auth & permissions — SimpleJWT configured, `IsOwnerOrAdmin`, `HasRole`, `IsAdminOrReadOnly` permissions
- [x] 1.8 Query optimization — `select_related`/`prefetch_related` in all service queries
- [x] 1.9 Admin configuration — Full admin for Item with list_display, filters, actions, fieldsets, query optimization
- [x] 1.10 Tests — Tests per layer: test_models, test_services, test_use_cases with factories and mocks
- [x] 1.11 Coding standards — Ruff config (`ruff.toml`), pre-commit hooks, pyproject.toml for pytest/coverage
- [x] 1.12 Production configs — Gunicorn config, JSON-ready logging, Sentry placeholder, security headers, throttling
- [x] 1.13 Example app — Full `apps/example/` with models, services, use_cases, serializers, views, filters, admin, tasks, signals, tests

## PHASE 2: django-celery-expert (Async Tasks) ✅
- [x] 2.1 Celery configuration — Proper app setup in `core/celery.py` with autodiscover, namespace config, separate Redis DBs
- [x] 2.2 Task patterns — Example tasks with `bind=True`, explicit names, pass IDs not objects, idempotent design
- [x] 2.3 Retry & error handling — `autoretry_for`, exponential backoff with jitter, manual retry, soft/hard time limits
- [x] 2.4 Periodic tasks — Beat schedule for cleanup task, `DatabaseScheduler` configured
- [x] 2.5 Django integration — `transaction.on_commit` pattern shown in signals, `celery_app` exported from `core/__init__.py`
- [x] 2.6 Monitoring — Prometheus metrics, structured logging for tasks, Flower ready (in optional deps)
- [x] 2.7 Docker deployment — Worker with `--max-tasks-per-child`, `--prefetch-multiplier=1`, beat with database scheduler, resource limits

## PHASE 3: refactordjango (Modernize) ✅
- [x] 3.1 Clean Architecture transforms — All transforms applied: fat views→use cases, service separation, exceptions→return values, Read/Write serializers
- [x] 3.2 Anti-patterns fixed — No N+1 queries, no fat views, no business logic in serializers, no mutable defaults, proper error handling
- [x] 3.3 Python 3.12+ features — Type parameter syntax (`class BaseQueryService[T]`), `type | None` unions, `@dataclass(slots=True)`, f-strings throughout
- [x] 3.4 Django 5+ patterns — `STORAGES` setting (replaces `STATICFILES_STORAGE`), `CONN_HEALTH_CHECKS`, modern TextChoices, proper ordering

## PHASE 4: Finalize ✅
- [x] 4.1 README.md — Complete rewrite with architecture docs, patterns, project structure, tech stack
- [x] 4.2 requirements.txt — Updated all deps (Django 5.1, Python 3.12, django-filter, pytest, ruff, factory-boy)
- [x] 4.3 Docker configs — Python 3.12-slim, Gunicorn instead of Daphne, proper healthchecks, resource limits
- [x] 4.4 Final review — All files consistent, no deprecated patterns, clean imports

## Summary of Changes

### Files Created (New)
- `core/models.py` — BaseModel, SoftDeleteModel
- `core/services.py` — BaseQueryService
- `core/use_cases.py` — BaseOutput, UseCase protocol
- `core/permissions.py` — Custom DRF permissions
- `core/pagination.py` — StandardPagination, CursorPagination
- `core/exceptions.py` — Custom exception handler
- `core/middleware.py` — Request logging middleware
- `apps/example/` — Complete example app (14 files)
- `gunicorn.conf.py` — Production Gunicorn config
- `ruff.toml` — Linting configuration
- `pyproject.toml` — pytest/coverage config
- `.pre-commit-config.yaml` — Pre-commit hooks
- `config/settings/test.py` — Test settings
- `tests/conftest.py` — Project-level fixtures

### Files Updated
- `config/settings/base.py` — Complete rewrite with Clean Architecture settings
- `config/settings/local.py` — Simplified, inherits properly
- `config/settings/production.py` — Security-hardened
- `config/settings/qa.py` — Cleaned up
- `core/__init__.py` — Exports celery_app
- `core/celery.py` — Proper Celery configuration
- `core/urls.py` — Added example app URLs
- `core/auth.py` — Modernized, removed anti-patterns
- `core/wsgi.py` — Fixed settings reference
- `core/asgi.py` — Fixed settings reference
- `requirements.txt` — All deps updated, testing/quality deps added
- `docker/Dockerfile.*` — Python 3.12, Gunicorn
- `docker/entrypoint.sh` — Cleaned up
- `local.yaml` — Healthchecks, proper worker config
- `production.yaml` — Gunicorn, resource limits, healthchecks
- `qa.yaml` — Updated
- `README.md` — Complete rewrite
