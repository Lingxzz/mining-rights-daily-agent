import pytest

from graph.workflow import build_graph
from services.config import Settings


@pytest.mark.asyncio
async def test_graph_execution_calls_all_workers(fake_mcp_client, fake_llm_client) -> None:
    graph = build_graph(
        settings=Settings(news_days=1),
        mcp_client=fake_mcp_client,
        llm_client=fake_llm_client,
    )

    state = await graph.ainvoke(
        {
            "user_query": "Generate today's briefing for Pilbara Lithium Mine",
            "mine": "Pilbara Lithium Mine",
            "logs": [],
        }
    )

    assert "Daily Mining Intelligence Briefing" in state["final_report"]
    assert {"search_news", "extract_resources", "get_trend"}.issubset(set(fake_mcp_client.calls))


@pytest.mark.asyncio
async def test_graph_infers_lithium_for_pilbara(fake_mcp_client, fake_llm_client) -> None:
    graph = build_graph(settings=Settings(), mcp_client=fake_mcp_client, llm_client=fake_llm_client)
    state = await graph.ainvoke({"user_query": "Generate today's briefing for Pilbara", "logs": []})

    assert state["commodity"] == "lithium"
    assert "Resource Reserve Information" in state["final_report"]
