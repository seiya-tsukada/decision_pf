"""Vercel Python Function entrypoint.

Vercel rewrites every `/api/*` request to this function (see vercel.json) and the
original path is preserved, so FastAPI's `/api/v1/...` routes match as-is.
The application code lives in `backend/app` and is bundled via `includeFiles`.
"""
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402

__all__ = ["app"]
