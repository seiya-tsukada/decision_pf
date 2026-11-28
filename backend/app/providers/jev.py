from typing import Any

class JevProvider:
    """Integration placeholder. Wire this to the official Jev SDK/API after confirming its current interface and license."""
    async def evaluate(self, pack: dict[str, Any], record: dict[str, Any], criteria: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Jev integration is not configured. Use DECISIONOPS_PROVIDER=mock or openrouter.")
