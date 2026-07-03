from datetime import UTC, datetime

import httpx
import pytest

from mcp_servers.mining_news_mcp import NewsService


class MockTransport(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        rss = """<?xml version="1.0"?>
        <rss><channel>
        <item><title>Pilbara update</title><link>https://example.com/a?utm=1</link>
        <description>Lithium development news.</description>
        <pubDate>Thu, 02 Jul 2026 08:00:00 GMT</pubDate></item>
        <item><title>Pilbara duplicate</title><link>https://example.com/a?utm=2</link>
        <description>Duplicate.</description>
        <pubDate>Thu, 02 Jul 2026 09:00:00 GMT</pubDate></item>
        </channel></rss>"""
        return httpx.Response(200, text=rss, request=request)


@pytest.mark.asyncio
async def test_search_news_parses_and_deduplicates() -> None:
    async with httpx.AsyncClient(transport=MockTransport()) as client:
        result = await NewsService(client).search_news("Pilbara lithium", 7)

    assert len(result) == 1
    assert result[0]["title"] == "Pilbara duplicate"
    assert result[0]["url"].startswith("https://example.com/a")


@pytest.mark.asyncio
async def test_fetch_article_strips_html() -> None:
    class HtmlTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                200,
                text="<html><script>x()</script><body><h1>Title</h1><p>Body text</p></body></html>",
                request=request,
            )

    async with httpx.AsyncClient(transport=HtmlTransport()) as client:
        body = await NewsService(client).fetch_article("https://example.com/article")

    assert "Title Body text" in body
    assert "script" not in body


def test_parse_time_handles_rfc822() -> None:
    parsed = NewsService._parse_time("Thu, 02 Jul 2026 08:00:00 GMT")
    assert parsed == datetime(2026, 7, 2, 8, 0, tzinfo=UTC)
