from schemas.state import AgentState
from services.mcp_client import MiningMCPClient


class PriceAgent:
    def __init__(self, mcp_client: MiningMCPClient) -> None:
        self._mcp_client = mcp_client

    async def __call__(self, state: AgentState) -> AgentState:
        commodity = state["commodity"]
        trend = await self._mcp_client.get_trend(commodity=commodity, days=14)
        return {
            "price_data": trend,
            "logs": [f"Price agent analyzed {commodity} trend"],
        }
