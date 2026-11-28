from uuid import uuid4
from app.packs.definitions import PACKS
from app.providers.mock import MockDecisionProvider
from app.providers.openrouter import OpenRouterProvider
from app.providers.jev import JevProvider
from app.core.config import settings

RUNS: dict[str, dict] = {}

def get_provider():
    name = settings.decisionops_provider.lower()
    if name == "openrouter": return OpenRouterProvider()
    if name == "jev": return JevProvider()
    return MockDecisionProvider()

async def execute(pack_id: str, records: list[dict], criteria_overrides: dict | None = None):
    pack = PACKS.get(pack_id)
    if not pack: raise KeyError(pack_id)
    criteria = criteria_overrides or {item["key"]: item for item in pack["criteria"]}
    provider = get_provider()
    results = []
    for index, record in enumerate(records):
        raw = await provider.evaluate(pack, record, criteria)
        results.append({
            "record_key": str(record.get("record_id") or record.get("id") or record.get("initiative") or f"ROW-{index + 1}"),
            "decision": raw.get("decision", "HOLD"),
            "score": raw.get("score"),
            "confidence": raw.get("confidence", "low"),
            "reasoning": raw.get("reasoning", []),
            "suggestions": raw.get("suggestions", []),
            "missing_information": raw.get("missing_information", []),
            "requires_human_review": True,
            "human_review": None,
        })
    run_id = str(uuid4())
    run = {"run_id": run_id, "pack_id": pack_id, "status": "completed", "total": len(results), "results": results}
    RUNS[run_id] = run
    return run
