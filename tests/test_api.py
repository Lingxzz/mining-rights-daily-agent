from fastapi.testclient import TestClient

from api.main import app


class FakeGraph:
    async def ainvoke(self, state):
        return {"final_report": f"# Daily Mining Intelligence Briefing: {state['mine']}"}


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Mining Rights Daily Agent" in response.text


def test_report_endpoint() -> None:
    with TestClient(app) as client:
        app.state.graph = FakeGraph()
        response = client.post("/report", json={"mine": "Pilbara Lithium Mine"})

    assert response.status_code == 200
    assert response.json()["report"].startswith("# Daily Mining Intelligence Briefing")
