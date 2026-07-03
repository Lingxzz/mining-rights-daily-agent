from typing import Annotated, TypedDict

from schemas.news import NewsSummary
from schemas.price import PriceTrend
from schemas.resource import ResourceExtraction


def merge_logs(left: list[str], right: list[str]) -> list[str]:
    return [*left, *right]


class AgentState(TypedDict, total=False):
    user_query: str
    mine: str
    commodity: str
    pdf_url: str
    plan: list[str]
    news_data: NewsSummary
    resource_data: ResourceExtraction
    price_data: PriceTrend
    risk_assessment: str
    final_report: str
    logs: Annotated[list[str], merge_logs]
