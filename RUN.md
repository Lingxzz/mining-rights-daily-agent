# Run In 5 Minutes

## Option 1: Docker

```bash
docker compose up --build
```

Open another terminal:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/report -H "Content-Type: application/json" -d '{"mine":"Pilbara Lithium Mine"}'
```

## Option 2: Local Python

```bash
uv venv --python 3.11
uv pip install -e ".[dev]"
uvicorn api.main:app --reload --port 8000
```

Run tests:

```bash
pytest
```

Run checks:

```bash
black --check .
ruff check .
mypy agents api graph mcp_servers schemas services
```
