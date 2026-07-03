import pytest

from schemas.news import NewsArticle
from schemas.price import PricePoint, PriceTrend
from schemas.resource import ResourceEstimate, ResourceExtraction


class FakeMCPClient:
    def __init__(self) -> None:
        self.calls: list[str] = []

    async def search_news(self, query: str, days: int) -> list[NewsArticle]:
        self.calls.append("search_news")
        return [
            NewsArticle(
                title="Pilbara lithium project secures permitting milestone",
                url="https://example.com/news/pilbara-permit",
                summary="Permitting progress supports development schedule.",
            )
        ]

    async def fetch_article(self, url: str) -> str:
        self.calls.append("fetch_article")
        return "Article body"

    async def extract_resources(self, pdf_url: str) -> ResourceExtraction:
        self.calls.append("extract_resources")
        return ResourceExtraction(
            indicated_resources=ResourceEstimate(
                tonnage="78.2 Mt",
                grade="1.18% Li2O",
                metal_content="923 kt",
            ),
            inferred_resources=ResourceEstimate(
                tonnage="36.4 Mt",
                grade="1.05% Li2O",
                metal_content="382 kt",
            ),
            source_url=pdf_url,
            extraction_method="test",
            confidence=0.9,
        )

    async def get_price(self, commodity: str, date: str) -> dict[str, str]:
        self.calls.append("get_price")
        return {
            "commodity": commodity,
            "current_price": "USD 14,250.00/t",
            "change_pct": "+0.25%",
            "trend": "range-bound",
        }

    async def get_trend(self, commodity: str, days: int) -> PriceTrend:
        self.calls.append("get_trend")
        return PriceTrend(
            commodity=commodity,
            current_price="USD 14,250.00/t",
            change_pct="+0.25%",
            trend="range-bound",
            points=[
                PricePoint(commodity=commodity, date="2026-07-01", price=14200),
                PricePoint(commodity=commodity, date="2026-07-02", price=14250),
            ],
        )


class FakeLLMClient:
    async def complete(self, system: str, prompt: str) -> str:
        return "Permitting and project development news remains constructive."


@pytest.fixture
def fake_mcp_client() -> FakeMCPClient:
    return FakeMCPClient()


@pytest.fixture
def fake_llm_client() -> FakeLLMClient:
    return FakeLLMClient()
