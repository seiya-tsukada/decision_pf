import csv
import io
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.core.config import settings
from app.packs.definitions import PACKS
from app.schemas import DecisionRequest, ReviewRequest
from app.services.decision import execute, RUNS

router = APIRouter()

# Vercel Functions reject request/response bodies over 4.5MB, so keep uploads below that.
MAX_CSV_BYTES = 4 * 1024 * 1024

@router.get("/health")
def health(): return {"status": "ok", "service": "decisionops-api", "provider": settings.decisionops_provider}

@router.get("/packs")
def list_packs(): return list(PACKS.values())

@router.get("/packs/{pack_id}")
def get_pack(pack_id: str):
    if pack_id not in PACKS: raise HTTPException(404, "Decision Pack not found")
    return PACKS[pack_id]

@router.post("/datasets/preview")
async def preview_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "CSV file required")
    content = await file.read(MAX_CSV_BYTES + 1)
    if len(content) > MAX_CSV_BYTES: raise HTTPException(413, "CSV must be 4MB or smaller")
    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
    except Exception as exc:
        raise HTTPException(400, f"Could not parse CSV: {exc}")
    return {"filename": file.filename, "columns": reader.fieldnames or [], "row_count": len(rows), "preview": rows[:10], "records": rows}

@router.post("/runs")
async def create_run(request: DecisionRequest):
    try: return await execute(request.pack_id, request.records, request.criteria_overrides)
    except KeyError: raise HTTPException(404, "Decision Pack not found")
    except NotImplementedError as exc: raise HTTPException(501, str(exc))
    except Exception as exc: raise HTTPException(502, f"Decision provider failed: {exc}")

@router.get("/runs/{run_id}")
def get_run(run_id: str):
    if run_id not in RUNS: raise HTTPException(404, "Run not found")
    return RUNS[run_id]

@router.post("/results/{run_id}/{result_index}/review")
def review_result(run_id: str, result_index: int, request: ReviewRequest):
    run = RUNS.get(run_id)
    if not run: raise HTTPException(404, "Run not found")
    if result_index < 0 or result_index >= len(run["results"]): raise HTTPException(404, "Result not found")
    review = {"human_verdict": request.human_verdict, "comment": request.comment}
    run["results"][result_index]["human_review"] = review
    return run["results"][result_index]
