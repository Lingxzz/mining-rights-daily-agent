from schemas.state import AgentState
from services.mcp_client import MiningMCPClient


class ResourceAgent:
    def __init__(self, mcp_client: MiningMCPClient) -> None:
        self._mcp_client = mcp_client

    async def __call__(self, state: AgentState) -> AgentState:
        resource_data = await self._mcp_client.extract_resources(state["pdf_url"])
        return {
            "resource_data": resource_data,
            "logs": [f"Resource agent extracted data with {resource_data.extraction_method}"],
        }
