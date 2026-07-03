from pydantic import BaseModel, Field


class PricePoint(BaseModel):
    commodity: str
    date: str
    price: float = Field(gt=0)
    currency: str = "USD"
    unit: str = "t"


class PriceTrend(BaseModel):
    commodity: str
    current_price: str
    change_pct: str
    trend: str
    points: list[PricePoint] = []
