from schemas.state import AgentState
from services.config import Settings


class SupervisorAgent:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def __call__(self, state: AgentState) -> AgentState:
        mine = (
            state.get("mine")
            or state["user_query"].replace("Generate today's briefing for", "").strip()
        )
        commodity = self._infer_commodity(mine)
        pdf_url = state.get("pdf_url") or self._settings.default_pdf_url
        if "example.com" in pdf_url:
            pdf_url = f"mock://ni43-101/{mine.replace(' ', '-').lower()}"
        return {
            "mine": mine,
            "commodity": commodity,
            "pdf_url": pdf_url,
            "plan": [
                "Collect mining news with citations",
                "Extract NI43-101 resource estimates",
                "Analyze commodity pricing trend",
                "Combine evidence into a markdown briefing",
            ],
            "logs": [f"Supervisor planned briefing for {mine}"],
        }

    @staticmethod
    def _infer_commodity(mine: str) -> str:
        normalized = mine.lower()
        if "lithium" in normalized or "pilbara" in normalized:
            return "lithium"
        if "copper" in normalized:
            return "copper"
        if "nickel" in normalized:
            return "nickel"
        if "gold" in normalized:
            return "gold"
        return "lithium"
