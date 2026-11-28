from typing import Any, Protocol

class DecisionProvider(Protocol):
    async def evaluate(self, pack: dict[str, Any], record: dict[str, Any], criteria: dict[str, Any]) -> dict[str, Any]: ...
