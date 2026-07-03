from schemas.news import NewsSummary
from schemas.state import AgentState
from services.config import Settings
from services.llm_client import LLMClient
from services.mcp_client import MiningMCPClient


class NewsAgent:
    def __init__(
        self,
        mcp_client: MiningMCPClient,
        llm_client: LLMClient,
        settings: Settings,
    ) -> None:
        self._mcp_client = mcp_client
        self._llm_client = llm_client
        self._settings = settings

    async def __call__(self, state: AgentState) -> AgentState:
        mine = state["mine"]
        query = f"{mine} mining lithium resource permits financing offtake"
        articles = await self._mcp_client.search_news(query=query, days=self._settings.news_days)
        bullets = [
            f"- {article.title}: {article.summary or 'No feed summary available'} ({article.url})"
            for article in articles[:5]
        ]
        summary = await self._llm_client.complete(
            "You summarize mining-sector news for investment and permitting teams.",
            "\n".join(bullets) or f"No recent articles found for {mine}.",
        )
        citations = [str(article.url) for article in articles[:5]]
        return {
            "news_data": NewsSummary(
                query=query,
                articles=articles,
                summary=summary,
                citations=citations,
            ),
            "logs": [f"News agent collected {len(articles)} articles"],
        }
