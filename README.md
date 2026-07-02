# User CRUD API

A FastAPI-based User CRUD API with in-memory storage.

## Description

#### FastAPI (Python 3.12), In-Memory Storage

## Project setup

```bash
1. git clone <repo-url>
```

```bash
2. python -m venv .venv
```

```bash
3. .venv\Scripts\activate   # Windows
   source .venv/bin/activate # macOS/Linux
```

```bash
4. pip install -r requirements.txt
```

```bash
5. cp .env.example .env
```

## Compile and run the project

```bash
# development (with auto-reload)
uvicorn app.main:app --reload

# production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Docker

```bash
# Start with docker-compose
docker-compose up -d

# Build only
docker build -t fastapi-user-crud .
```

## Linting & Formatting

```bash
# Lint
ruff check .

# Auto-fix lint issues
ruff check --fix .

# Format
ruff format .
```

## Testing

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app
```

## Pre-commit Hooks

```bash
# Install hooks (one-time setup)
pip install pre-commit
pre-commit install
```

## Built-in API documentation

Visit [http://localhost:8000/docs](http://localhost:8000/docs) to view the interactive Swagger docs for the API.

## Local development URLs

- API Base URL: [http://localhost:8000/api/v1](http://localhost:8000/api/v1)
- Health Check: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)
- Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Reference Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
