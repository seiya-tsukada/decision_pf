import asyncio
from uuid import uuid4
from app.packs.definitions import PACKS
from app.providers.mock import MockDecisionProvider
from app.providers.openrouter import OpenRouterProvider
from app.providers.jev import JevProvider
from app.core.config import settings

# NOTE: In-memory store (MVP only). On Vercel each function instance has its own
# memory and instances are recycled, so runs are not shared or durable there.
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
    # Evaluate records concurrently (bounded) so remote providers fit within the
    # serverless function time limit. Result order still matches input order.
    semaphore = asyncio.Semaphore(max(1, settings.provider_concurrency))

    async def evaluate(record: dict):
        async with semaphore:
            return await provider.evaluate(pack, record, criteria)

    raws = await asyncio.gather(*(evaluate(record) for record in records))
    results = []
    for index, (record, raw) in enumerate(zip(records, raws)):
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
