from datetime import UTC, datetime, timedelta
from typing import Any, Protocol

from schemas.price import PricePoint, PriceTrend

FastMCPClass: Any
try:
    from mcp.server.fastmcp import FastMCP as FastMCPClass
except Exception:  # pragma: no cover
    FastMCPClass = None


class PriceProvider(Protocol):
    async def get_point(self, commodity: str, date: str) -> PricePoint: ...

    async def get_points(self, commodity: str, days: int) -> list[PricePoint]: ...


class MockPriceProvider:
    _base_prices = {
        "lithium": 14250.0,
        "copper": 9750.0,
        "nickel": 18600.0,
        "gold": 2320.0,
    }

    async def get_point(self, commodity: str, date: str) -> PricePoint:
        normalized = commodity.lower()
        base = self._base_prices.get(normalized, 1000.0)
        daily_offset = (sum(ord(char) for char in f"{normalized}{date}") % 17) - 8
        return PricePoint(
            commodity=commodity,
            date=date,
            price=round(base * (1 + daily_offset / 1000), 2),
        )

    async def get_points(self, commodity: str, days: int) -> list[PricePoint]:
        today = datetime.now(UTC).date()
        return [
            await self.get_point(commodity, (today - timedelta(days=offset)).isoformat())
            for offset in reversed(range(days))
        ]


class PriceService:
    def __init__(self, provider: PriceProvider | None = None) -> None:
        self._provider = provider or MockPriceProvider()

    async def get_price(self, commodity: str, date: str) -> dict[str, str]:
        points = await self._provider.get_points(commodity, 7)
        current = await self._provider.get_point(commodity, date)
        start = points[0].price
        change = ((current.price - start) / start) * 100
        return PriceTrend(
            commodity=commodity,
            current_price=f"{current.currency} {current.price:,.2f}/{current.unit}",
            change_pct=f"{change:+.2f}%",
            trend=self._trend_label(change),
            points=[*points, current],
        ).model_dump(mode="json", exclude={"points"})

    async def get_trend(self, commodity: str, days: int) -> dict[str, object]:
        points = await self._provider.get_points(commodity, days)
        change = (
            ((points[-1].price - points[0].price) / points[0].price) * 100 if len(points) > 1 else 0
        )
        return PriceTrend(
            commodity=commodity,
            current_price=f"{points[-1].currency} {points[-1].price:,.2f}/{points[-1].unit}",
            change_pct=f"{change:+.2f}%",
            trend=self._trend_label(change),
            points=points,
        ).model_dump(mode="json")

    @staticmethod
    def _trend_label(change: float) -> str:
        if change > 1:
            return "upward momentum"
        if change < -1:
            return "downward pressure"
        return "range-bound"


mcp: Any | None = FastMCPClass("lme-price-mcp") if FastMCPClass is not None else None
_service = PriceService()


async def get_price(commodity: str, date: str) -> dict[str, str]:
    return await _service.get_price(commodity=commodity, date=date)


async def get_trend(commodity: str, days: int) -> dict[str, object]:
    return await _service.get_trend(commodity=commodity, days=days)


if mcp is not None:
    mcp.tool()(get_price)
    mcp.tool()(get_trend)


if __name__ == "__main__" and mcp is not None:
    mcp.run()
