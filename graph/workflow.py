from typing import Any

from langgraph.graph import END, START, StateGraph

from agents.news_agent import NewsAgent
from agents.price_agent import PriceAgent
from agents.report_agent import ReportAgent
from agents.resource_agent import ResourceAgent
from agents.supervisor import SupervisorAgent
from schemas.state import AgentState
from services.config import Settings, get_settings
from services.llm_client import LLMClient
from services.mcp_client import MiningMCPClient


def build_graph(
    settings: Settings | None = None,
    mcp_client: MiningMCPClient | None = None,
    llm_client: LLMClient | None = None,
) -> Any:
    resolved_settings = settings or get_settings()
    resolved_mcp_client = mcp_client or MiningMCPClient()
    resolved_llm_client = llm_client or LLMClient(resolved_settings)

    graph = StateGraph(AgentState)
    graph.add_node("supervisor", SupervisorAgent(resolved_settings))
    graph.add_node(
        "news_agent",
        NewsAgent(resolved_mcp_client, resolved_llm_client, resolved_settings),
    )
    graph.add_node("resource_agent", ResourceAgent(resolved_mcp_client))
    graph.add_node("price_agent", PriceAgent(resolved_mcp_client))
    graph.add_node("report_agent", ReportAgent(resolved_llm_client))

    graph.add_edge(START, "supervisor")
    graph.add_edge("supervisor", "news_agent")
    graph.add_edge("supervisor", "resource_agent")
    graph.add_edge("supervisor", "price_agent")
    graph.add_edge(["news_agent", "resource_agent", "price_agent"], "report_agent")
    graph.add_edge("report_agent", END)
    return graph.compile()


async def run_report_graph(mine: str) -> str:
    app = build_graph()
    state = await app.ainvoke(
        {
            "user_query": f"为 {mine} 生成今日中文矿业简报",
            "mine": mine,
            "logs": [],
        }
    )
    return str(state["final_report"])
