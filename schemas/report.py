from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    mine: str = Field(min_length=2, examples=["Pilbara Lithium Mine"])


class ReportResponse(BaseModel):
    report: str
