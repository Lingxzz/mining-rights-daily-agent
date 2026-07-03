# Mining Rights Daily Agent

Production-style demo of a multi-agent mining intelligence system. The API accepts a mine name and returns a Markdown daily briefing with news, NI43-101-style resource extraction, commodity price trend analysis, risk assessment, and source references.

## Architecture

```text
User -> FastAPI -> Supervisor Agent -> parallel News/Resource/Price Agents -> Report Agent -> Markdown
```

The LangGraph workflow uses a shared typed state:

- `user_query`
- `news_data`
- `resource_data`
- `price_data`
- `final_report`

MCP-style tool modules:

- `mining-news-mcp`: RSS search and article fetch using Mining.com RSS and Google News RSS.
- `mineral-pdf-mcp`: NI43-101 resource extraction using PyMuPDF, pdfplumber, and an OCR provider abstraction.
- `lme-price-mcp`: mock commodity provider with an interface ready for LME or SHFE replacement.

Diagrams are stored in `docs/`.

## Setup

```bash
uv venv --python 3.11
uv pip install -e ".[dev]"
cp .env.example .env
```

## Run

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Then call:

```bash
curl -X POST http://127.0.0.1:8000/report \
  -H "Content-Type: application/json" \
  -d '{"mine":"Pilbara Lithium Mine"}'
```

## Docker

```bash
docker compose up --build
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

## Quality

```bash
black .
ruff check .
mypy agents api graph mcp_servers schemas services
pytest
```

## API

### `GET /health`

Response:

```json
{"status":"ok"}
```

### `POST /report`

Request:

```json
{"mine":"Pilbara Lithium Mine"}
```

Response:

```json
{"report":"# Daily Mining Intelligence Briefing: Pilbara Lithium Mine\n..."}
```
