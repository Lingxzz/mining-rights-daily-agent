from mcp_servers.lme_price_mcp import get_price, get_trend
from mcp_servers.mineral_pdf_mcp import extract_resources
from mcp_servers.mining_news_mcp import fetch_article, search_news
from schemas.news import NewsArticle
from schemas.price import PriceTrend
from schemas.resource import ResourceExtraction


class MiningMCPClient:
    async def search_news(self, query: str, days: int) -> list[NewsArticle]:
        return [NewsArticle.model_validate(item) for item in await search_news(query, days)]

    async def fetch_article(self, url: str) -> str:
        return await fetch_article(url)

    async def extract_resources(self, pdf_url: str) -> ResourceExtraction:
        return ResourceExtraction.model_validate(await extract_resources(pdf_url))

    async def get_price(self, commodity: str, date: str) -> dict[str, str]:
        return await get_price(commodity, date)

    async def get_trend(self, commodity: str, days: int) -> PriceTrend:
        return PriceTrend.model_validate(await get_trend(commodity, days))
