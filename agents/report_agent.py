from schemas.state import AgentState
from services.llm_client import LLMClient


class ReportAgent:
    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client

    async def __call__(self, state: AgentState) -> AgentState:
        risk_assessment = self._risk_assessment(state)
        report = self._render_report(state, risk_assessment)
        return {
            "risk_assessment": risk_assessment,
            "final_report": report,
            "logs": ["Report agent generated markdown briefing"],
        }

    def _risk_assessment(self, state: AgentState) -> str:
        price = state["price_data"]
        resources = state["resource_data"]
        risk_flags = []
        if price.trend == "downward pressure":
            risk_flags.append("commodity price softness may reduce near-term project margins")
        if resources.confidence < 0.5:
            risk_flags.append(
                "resource disclosure confidence is limited and needs source verification"
            )
        if not state["news_data"].articles:
            risk_flags.append("limited recent news flow increases information risk")
        if not risk_flags:
            risk_flags.append(
                "near-term risk is balanced, with monitoring focused on permits and pricing"
            )
        return "; ".join(risk_flags).capitalize() + "."

    @staticmethod
    def _render_report(state: AgentState, risk_assessment: str) -> str:
        mine = state["mine"]
        news = state["news_data"]
        resources = state["resource_data"]
        price = state["price_data"]
        indicated = resources.indicated_resources
        inferred = resources.inferred_resources
        citations = (
            "\n".join(f"- {url}" for url in news.citations) or "- No recent RSS sources found"
        )
        price_points = "\n".join(
            f"- {point.date}: {point.currency} {point.price:,.2f}/{point.unit}"
            for point in price.points[-5:]
        )
        return f"""# Daily Mining Intelligence Briefing: {mine}

## Executive Summary
{news.summary}

## Mining News Summary
{news.summary}

## Resource Reserve Information
- Source: {resources.source_url}
- Extraction method: {resources.extraction_method}
- Confidence: {resources.confidence:.0%}
- Indicated resources: {indicated.tonnage}, {indicated.grade}, {indicated.metal_content}
- Inferred resources: {inferred.tonnage}, {inferred.grade}, {inferred.metal_content}

## Commodity Price Analysis
- Commodity: {price.commodity}
- Current price: {price.current_price}
- Change: {price.change_pct}
- Trend: {price.trend}

Recent points:
{price_points}

## Risk Assessment
{risk_assessment}

## Source References
{citations}
"""
