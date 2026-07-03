from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import quote_plus

import feedparser
import httpx
from bs4 import BeautifulSoup
from pydantic import AnyUrl, BaseModel

from services.config import get_settings
from services.logging import get_logger

FastMCPClass: Any
try:
    from mcp.server.fastmcp import FastMCP as FastMCPClass
except Exception:  # pragma: no cover
    FastMCPClass = None

logger = get_logger(__name__)


class NewsArticleOut(BaseModel):
    title: str
    url: AnyUrl
    summary: str = ""
    publish_time: datetime | None = None


class NewsService:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client

    async def search_news(self, query: str, days: int) -> list[dict[str, object]]:
        feeds = self._feed_urls(query)
        articles: list[NewsArticleOut] = []
        for feed_url in feeds:
            try:
                articles.extend(await self._parse_feed(feed_url, days))
            except Exception as exc:
                logger.warning("news_feed_failed", feed_url=feed_url, error=str(exc))
        return [article.model_dump(mode="json") for article in self._dedupe(articles)]

    async def fetch_article(self, url: str) -> str:
        close_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=get_settings().request_timeout_seconds)
        try:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            return " ".join(soup.get_text(" ").split())[:5000]
        finally:
            if close_client:
                await client.aclose()

    async def _parse_feed(self, feed_url: str, days: int) -> list[NewsArticleOut]:
        close_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=get_settings().request_timeout_seconds)
        try:
            response = await client.get(feed_url, follow_redirects=True)
            response.raise_for_status()
            parsed = feedparser.parse(response.text)
            cutoff = datetime.now(UTC) - timedelta(days=days)
            articles = []
            for entry in parsed.entries:
                published = self._parse_time(entry.get("published") or entry.get("updated"))
                if published and published < cutoff:
                    continue
                title = str(entry.get("title", "")).strip()
                link = str(entry.get("link", "")).strip()
                if not title or not link:
                    continue
                articles.append(
                    NewsArticleOut(
                        title=title,
                        url=link,
                        summary=BeautifulSoup(
                            str(entry.get("summary", "")), "html.parser"
                        ).get_text(" ", strip=True),
                        publish_time=published,
                    )
                )
            return articles
        finally:
            if close_client:
                await client.aclose()

    @staticmethod
    def _feed_urls(query: str) -> list[str]:
        encoded = quote_plus(query)
        return [
            "https://www.mining.com/feed/",
            f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en",
        ]

    @staticmethod
    def _parse_time(value: object) -> datetime | None:
        if not value:
            return None
        try:
            dt = parsedate_to_datetime(str(value))
            return dt.astimezone(UTC) if dt.tzinfo else dt.replace(tzinfo=UTC)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _dedupe(articles: list[NewsArticleOut]) -> list[NewsArticleOut]:
        seen: set[str] = set()
        unique: list[NewsArticleOut] = []
        for article in sorted(
            articles,
            key=lambda item: item.publish_time or datetime.min,
            reverse=True,
        ):
            key = str(article.url).split("?")[0].lower()
            if key in seen:
                continue
            seen.add(key)
            unique.append(article)
        return unique[:10]


mcp: Any | None = FastMCPClass("mining-news-mcp") if FastMCPClass is not None else None
_service = NewsService()


async def search_news(query: str, days: int) -> list[dict[str, object]]:
    return await _service.search_news(query=query, days=days)


async def fetch_article(url: str) -> str:
    return await _service.fetch_article(url=url)


if mcp is not None:
    mcp.tool()(search_news)
    mcp.tool()(fetch_article)


if __name__ == "__main__" and mcp is not None:
    mcp.run()
