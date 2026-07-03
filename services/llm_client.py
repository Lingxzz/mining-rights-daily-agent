import httpx

from services.config import Settings


class LLMClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings
        self._client = client

    async def complete(self, system: str, prompt: str) -> str:
        if not self._settings.llm_enabled or not self._settings.openai_api_key:
            return self._fallback(prompt)

        close_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self._settings.request_timeout_seconds)
        try:
            response = await client.post(
                f"{self._settings.openai_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {self._settings.openai_api_key}"},
                json={
                    "model": self._settings.openai_model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                },
            )
            response.raise_for_status()
            data = response.json()
            return str(data["choices"][0]["message"]["content"])
        finally:
            if close_client:
                await client.aclose()

    @staticmethod
    def _fallback(prompt: str) -> str:
        lines = [line.strip("- ") for line in prompt.splitlines() if line.strip()]
        return " ".join(lines[:6])[:900]
