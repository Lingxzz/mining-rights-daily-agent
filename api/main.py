from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from graph.workflow import build_graph
from schemas.report import ReportRequest, ReportResponse
from services.config import Settings, get_settings
from services.logging import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.graph = build_graph(settings=settings)
    yield


app = FastAPI(title="Mining Rights Daily Agent", version="0.1.0", lifespan=lifespan)
SettingsDependency = Annotated[Settings, Depends(get_settings)]


def get_graph() -> Any:
    return app.state.graph


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Mining Rights Daily Agent</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; color: #172026; }
    main { max-width: 920px; margin: 0 auto; }
    label { display: block; font-weight: 700; margin-bottom: 8px; }
    input { width: 100%; padding: 12px; border: 1px solid #b8c2cc; border-radius: 6px; }
    button {
      margin-top: 12px;
      padding: 10px 16px;
      border: 0;
      border-radius: 6px;
      background: #166534;
      color: white;
      cursor: pointer;
    }
    pre {
      white-space: pre-wrap;
      background: #f6f8fa;
      padding: 18px;
      border-radius: 6px;
      overflow: auto;
    }
  </style>
</head>
<body>
  <main>
    <h1>Mining Rights Daily Agent</h1>
    <form id="report-form">
      <label for="mine">Mine</label>
      <input id="mine" name="mine" value="Pilbara Lithium Mine">
      <button type="submit">Generate Report</button>
    </form>
    <h2>Markdown Report</h2>
    <pre id="output">Ready.</pre>
  </main>
  <script>
    const form = document.getElementById("report-form");
    const output = document.getElementById("output");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      output.textContent = "Generating...";
      const response = await fetch("/report", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({mine: document.getElementById("mine").value})
      });
      const data = await response.json();
      output.textContent = response.ok ? data.report : JSON.stringify(data, null, 2);
    });
  </script>
</body>
</html>"""


@app.post("/report", response_model=ReportResponse)
async def create_report(
    request: ReportRequest,
    _settings: SettingsDependency,
) -> ReportResponse:
    try:
        graph = get_graph()
        state = await graph.ainvoke(
            {
                "user_query": f"为 {request.mine} 生成今日中文矿业简报",
                "mine": request.mine,
                "logs": [],
            }
        )
        return ReportResponse(report=str(state["final_report"]))
    except Exception as exc:
        logger.exception("report_generation_failed", mine=request.mine, error=str(exc))
        raise HTTPException(status_code=500, detail="report generation failed") from exc

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )