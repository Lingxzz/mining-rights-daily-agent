from datetime import datetime

from pydantic import AnyUrl, BaseModel, ConfigDict, Field


class NewsArticle(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: str = Field(min_length=1)
    url: AnyUrl
    summary: str = ""
    publish_time: datetime | None = None
    source: str = ""


class NewsSummary(BaseModel):
    query: str
    articles: list[NewsArticle]
    summary: str
    citations: list[str]
