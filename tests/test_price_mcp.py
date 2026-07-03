import pytest

from mcp_servers.lme_price_mcp import PriceService


@pytest.mark.asyncio
async def test_get_price_returns_expected_schema() -> None:
    result = await PriceService().get_price("lithium", "2026-07-02")

    assert result["commodity"] == "lithium"
    assert "USD" in result["current_price"]
    assert result["trend"] in {"upward momentum", "downward pressure", "range-bound"}


@pytest.mark.asyncio
async def test_get_trend_returns_requested_points() -> None:
    result = await PriceService().get_trend("copper", 5)

    assert len(result["points"]) == 5
    assert result["commodity"] == "copper"
